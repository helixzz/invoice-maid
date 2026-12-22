"""QR code decoding and multimodal receipt photo analysis for offline invoice claiming."""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
import importlib
import io
import logging
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

WECHAT_ONLY_HINTS = (
    "weixin://",
    "wx.tenpay.com",
    "mp.weixin.qq.com/s",
    "open.weixin.qq.com",
)


class ReceiptVisionSummary(BaseModel):
    """Structured receipt metadata extracted by VLM from an offline consumption photo."""

    is_invoice_qr_receipt: bool = Field(
        default=False,
        description="True if photo shows a merchant receipt/QR code used to apply for an invoice.",
    )
    code_type: Literal["standard_qr", "wechat_miniprogram_code", "alipay_code", "no_code"] = Field(
        default="no_code",
        description=(
            "Visual type of scan code on the slip: "
            "'wechat_miniprogram_code' for circular sunflower-shaped WeChat Mini Program codes (微信小程序码/太阳码), "
            "'alipay_code' for Alipay-only codes, "
            "'standard_qr' for normal square QR codes, or 'no_code' if none visible."
        ),
    )
    qr_bbox_1000: list[int] = Field(
        default_factory=list,
        description=(
            "Optional [ymin, xmin, ymax, xmax] bounding box of the invoice QR code normalized to 0..1000."
        ),
    )
    merchant_name: str = Field(default="", description="Merchant / store name if visible.")
    amount: Decimal | None = Field(default=None, description="Consumption total amount if visible.")
    currency: str = Field(default="CNY", description="ISO 4217 currency code.")
    receipt_date: date | None = Field(default=None, description="Consumption date YYYY-MM-DD if visible.")
    summary: str = Field(default="", description="Short one-line summary of the receipt.")


@dataclass
class DecodedReceipt:
    qr_urls: list[str] = field(default_factory=list)
    code_type: str = "no_code"
    merchant_name: str = ""
    amount: Decimal | None = None
    currency: str = "CNY"
    receipt_date: date | None = None
    summary: str = ""
    is_wechat_only: bool = False

    @property
    def primary_qr_url(self) -> str:
        return self.qr_urls[0] if self.qr_urls else ""


def is_wechat_only_url(url: str) -> bool:
    lowered = (url or "").strip().lower()
    return any(hint in lowered for hint in WECHAT_ONLY_HINTS)


def _load_decoders() -> tuple[Any, Any, Any, Any | None, Any | None]:
    """Load PIL helpers and available QR decoders (pyzbar and/or zxingcpp)."""
    pil_image = importlib.import_module("PIL.Image")
    pil_ops = importlib.import_module("PIL.ImageOps")
    pil_filter = importlib.import_module("PIL.ImageFilter")

    pyzbar_mod: Any | None = None
    zxing_mod: Any | None = None
    try:
        pyzbar_mod = importlib.import_module("pyzbar.pyzbar")
    except ImportError:
        pyzbar_mod = None
    try:
        zxing_mod = importlib.import_module("zxingcpp")
    except ImportError:
        zxing_mod = None
    return pil_image, pil_ops, pil_filter, pyzbar_mod, zxing_mod


def _decode_with_engines(candidate: Any, pyzbar_mod: Any | None, zxing_mod: Any | None) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()

    def _collect(raw_text: str) -> None:
        raw = raw_text.strip()
        if raw and raw.lower().startswith(("http://", "https://", "weixin://")) and raw not in seen:
            seen.add(raw)
            urls.append(raw)

    if zxing_mod is not None:
        try:
            for item in zxing_mod.read_barcodes(
                candidate,
                try_rotate=True,
                try_downscale=True,
                try_invert=True,
            ):
                _collect(getattr(item, "text", "") or "")
        except Exception:  # pragma: no cover - defensive zxingcpp image format edge
            pass

    if not urls and pyzbar_mod is not None:
        for obj in pyzbar_mod.decode(candidate):
            _collect((obj.data or b"").decode("utf-8", errors="ignore"))

    return urls


def _flatten_illumination(gray: Any, pil_image: Any, pil_filter: Any) -> Any:
    """Normalize uneven shadows/glare on thermal paper via local background division."""
    radius = max(12, min(gray.size) // 25)
    bg = gray.filter(pil_filter.GaussianBlur(radius=radius))
    g_bytes = gray.tobytes()
    b_bytes = bg.tobytes()
    norm = bytes(min(255, (g * 235) // max(b, 20)) for g, b in zip(g_bytes, b_bytes))
    return pil_image.frombytes("L", gray.size, norm)


def _build_repair_candidates(
    img: Any,
    pil_image: Any,
    pil_ops: Any,
    pil_filter: Any,
    *,
    is_tight_crop: bool = False,
) -> list[Any]:
    """Build multi-pass repair images handling thermal missing lines, low contrast, and small QRs."""
    candidates: list[Any] = [img]
    gray = img.convert("L")
    min3 = gray.filter(pil_filter.MinFilter(3))
    close3 = min3.filter(pil_filter.MaxFilter(3))
    candidates.extend([gray, pil_ops.autocontrast(gray, cutoff=1), close3, min3])

    flat = _flatten_illumination(gray, pil_image, pil_filter)
    flat_ac = pil_ops.autocontrast(flat, cutoff=2)
    flat_close3 = flat_ac.filter(pil_filter.MinFilter(3)).filter(pil_filter.MaxFilter(3))
    flat_close5 = flat_ac.filter(pil_filter.MinFilter(5)).filter(pil_filter.MaxFilter(5))
    candidates.extend([flat_ac, flat_close3, flat_close5])

    # Directional closing along X and Y repairs vertical/horizontal thermal print-head dead-pixel lines
    w, h = flat_ac.size
    if w >= 60 and h >= 60:
        dx = (
            flat_ac.resize((max(1, w // 2), h), pil_image.Resampling.BILINEAR)
            .filter(pil_filter.MinFilter(3))
            .filter(pil_filter.MaxFilter(3))
            .resize((w, h), pil_image.Resampling.BICUBIC)
        )
        dy = (
            flat_ac.resize((w, max(1, h // 2)), pil_image.Resampling.BILINEAR)
            .filter(pil_filter.MinFilter(3))
            .filter(pil_filter.MaxFilter(3))
            .resize((w, h), pil_image.Resampling.BICUBIC)
        )
        candidates.extend([dx, dy])

    if not is_tight_crop and w >= 320 and h >= 320:
        half = flat_ac.resize((w // 2, h // 2), pil_image.Resampling.LANCZOS)
        candidates.append(half.filter(pil_filter.MinFilter(3)).filter(pil_filter.MaxFilter(3)))
        # Also test lower/upper half crops where receipt QRs usually sit
        candidates.append(flat_ac.crop((0, h // 3, w, h)))

    if is_tight_crop and max(w, h) <= 900:
        scale = 3 if max(w, h) < 420 else 2
        up = flat_ac.resize((w * scale, h * scale), pil_image.Resampling.BICUBIC)
        candidates.extend([
            up,
            up.filter(pil_filter.MinFilter(7)).filter(pil_filter.MaxFilter(7)),
            up.filter(pil_filter.MinFilter(9)).filter(pil_filter.MaxFilter(9)),
        ])

    for thresh in (165, 130):
        candidates.append(flat_close3.point(lambda p, t=thresh: 255 if p > t else 0, mode="1"))

    return candidates


def decode_qr_urls_from_image(
    image_bytes: bytes,
    *,
    bbox_1000: list[int] | None = None,
) -> list[str]:
    """Extract URL QR codes from a receipt photo using zxing-cpp + pyzbar with thermal-defect repair."""
    if not image_bytes:
        return []
    try:
        pil_image, pil_ops, pil_filter, pyzbar_mod, zxing_mod = _load_decoders()
    except ImportError:
        logger.warning("PIL unavailable — QR photo decoding disabled")
        return []

    if pyzbar_mod is None and zxing_mod is None:
        logger.warning("Both pyzbar and zxingcpp unavailable — QR photo decoding disabled")
        return []

    try:
        img = pil_image.open(io.BytesIO(image_bytes))
        img = pil_ops.exif_transpose(img)
    except Exception as exc:
        logger.warning("Failed to open receipt image for QR decoding: %s", exc)
        return []

    is_tight_crop = False
    if bbox_1000 and len(bbox_1000) == 4:
        ymin, xmin, ymax, xmax = bbox_1000
        if 0 <= ymin < ymax <= 1000 and 0 <= xmin < xmax <= 1000:
            w, h = img.size
            pad_x = int((xmax - xmin) * w / 1000.0 * 0.15)
            pad_y = int((ymax - ymin) * h / 1000.0 * 0.15)
            left = max(0, int(xmin * w / 1000.0) - pad_x)
            top = max(0, int(ymin * h / 1000.0) - pad_y)
            right = min(w, int(xmax * w / 1000.0) + pad_x)
            bottom = min(h, int(ymax * h / 1000.0) + pad_y)
            if right - left >= 20 and bottom - top >= 20:
                img = img.crop((left, top, right, bottom))
                is_tight_crop = True

    candidates = _build_repair_candidates(img, pil_image, pil_ops, pil_filter, is_tight_crop=is_tight_crop)
    for candidate in candidates:
        urls = _decode_with_engines(candidate, pyzbar_mod, zxing_mod)
        if urls:
            return urls
    return []


async def analyze_receipt_photo(
    db: AsyncSession,
    ai: Any,
    image_bytes: bytes,
) -> DecodedReceipt:
    """Decode QR URL(s) and enrich merchant/amount/code_type metadata via VLM (with bbox retry)."""
    qr_urls = decode_qr_urls_from_image(image_bytes)
    result = DecodedReceipt(
        qr_urls=qr_urls,
        code_type="standard_qr" if qr_urls else "no_code",
        is_wechat_only=bool(qr_urls and is_wechat_only_url(qr_urls[0])),
    )

    if ai is not None and image_bytes and hasattr(ai, "_create_structured_with_fallback"):
        try:
            runtime_settings = await ai._resolve_runtime_settings(db)
            img_b64 = base64.b64encode(image_bytes).decode("ascii")
            vision_model = str(runtime_settings.get("llm_vision_model", "")).strip()
            vision: ReceiptVisionSummary = await ai._create_structured_with_fallback(
                runtime_settings=runtime_settings,
                response_model=ReceiptVisionSummary,
                preferred_first_model=vision_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Inspect the photo of a Chinese/international receipt or invoice slip. "
                            "Identify code_type carefully: circular sunflower-like radial dot codes are "
                            "'wechat_miniprogram_code' (微信小程序码/太阳码), normal square 3-corner-box codes are "
                            "'standard_qr', Alipay-branded codes are 'alipay_code', otherwise 'no_code'. "
                            "When a square QR code is visible, also provide qr_bbox_1000 as [ymin, xmin, ymax, xmax] "
                            "normalized 0..1000 around the QR code. "
                            "Extract merchant_name, amount, currency, receipt_date, and a concise summary."
                        ),
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Extract receipt metadata, code_type, and qr_bbox_1000 as JSON."},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
                        ],
                    },
                ],
            )
            if not qr_urls:
                # VLM-guided tight crop + 2x/3x upscale + heavy morphological repair retry!
                if vision.code_type == "standard_qr" and len(vision.qr_bbox_1000) == 4:
                    bbox_urls = decode_qr_urls_from_image(image_bytes, bbox_1000=vision.qr_bbox_1000)
                    if bbox_urls:
                        result.qr_urls = bbox_urls
                        result.code_type = "standard_qr"
                        result.is_wechat_only = is_wechat_only_url(bbox_urls[0])
                if not result.qr_urls:
                    result.code_type = vision.code_type
                    if vision.code_type == "wechat_miniprogram_code":
                        result.is_wechat_only = True
            result.merchant_name = (vision.merchant_name or "").strip()
            result.amount = vision.amount
            result.currency = (vision.currency or "CNY").strip().upper()[:8]
            result.receipt_date = vision.receipt_date
            result.summary = (vision.summary or "").strip()
        except Exception as exc:
            logger.warning("VLM receipt metadata analysis failed (continuing with QR result): %s", exc)

    return result
