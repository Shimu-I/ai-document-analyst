"""The logo: a deep-green tile with a document, its folded corner, and the Markdown mark (M and a down arrow) on it."""
from __future__ import annotations

LOGO_SVG = (
    '<svg class="logo" viewBox="0 0 32 32" aria-hidden="true">'
    '<defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3C8060"/><stop offset="1" stop-color="#1B4430"/></linearGradient></defs>'
    '<rect width="32" height="32" rx="9" fill="url(#lg)"/>'
    '<path d="M10.5 6h8l5 5v14.5a1.5 1.5 0 0 1-1.5 1.5H10.5A1.5 1.5 0 0 1 9 25.5v-18A1.5 1.5 0 0 1 10.5 6z" fill="#FCF4DB"/>'
    '<path d="M18.5 6l5 5H20a1.5 1.5 0 0 1-1.5-1.5z" fill="#B7CDA4"/>'
    '<rect x="12" y="12" width="6" height="1.6" rx=".8" fill="#9DB88B"/>'
    '<path d="M11.8 23v-5.2l2.3 2.9 2.3-2.9V23M20.4 17.8v5.1m-1.7-1.7 1.7 1.8 1.7-1.8" fill="none" stroke="#1F4A35" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M26.5 2.5c.3 2 1.3 3 3.3 3.3-2 .3-3 1.3-3.3 3.3-.3-2-1.3-3-3.3-3.3 2-.3 3-1.3 3.3-3.3z" fill="#E8C98A"/>'
    '</svg>'
)
