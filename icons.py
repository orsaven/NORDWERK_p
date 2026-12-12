"""Decorative icons shared by the Polish and English page templates."""

ICONS = {
    "mail": (
        '<rect x="3" y="5" width="18" height="14" rx="2"/>'
        '<path d="m3.7 6.5 8.3 6 8.3-6"/>'
    ),
    "phone": (
        '<path d="M8.2 4H5.7A1.7 1.7 0 0 0 4 5.7 14.3 14.3 0 0 0 18.3 20'
        'a1.7 1.7 0 0 0 1.7-1.7v-2.5l-4.3-1.6-1.8 2a11 11 0 0 1-6.1-6.1'
        'l2-1.8L8.2 4Z"/>'
    ),
    "map-pin": (
        '<path d="M19 10.1c0 4.7-7 10.4-7 10.4s-7-5.7-7-10.4a7 7 0 0 1 14 0Z"/>'
        '<circle cx="12" cy="10" r="2.25"/>'
    ),
    "conversation": (
        '<path d="M20.5 12a6.1 6.1 0 0 1-6.1 6.1H10l-4.5 2.4v-3.1'
        'A6.1 6.1 0 0 1 8.7 6h5.7a6.1 6.1 0 0 1 6.1 6Z"/>'
        '<path d="M8.5 10.5h7m-7 3h4.5"/>'
    ),
    "plan": (
        '<path d="M5 3.5h10l4 4v13H5v-17Zm10 0v4h4m-10 3v6h6v-3h-3v-3H9Z"/>'
    ),
    "build": (
        '<path d="M3 20.5h18M5 20.5v-14L12 3l7 3.5v14m-7-17v17M5 11h14m-14 4.5h14"/>'
    ),
    "checklist": (
        '<path d="M9 5H6v15h12V5h-3m-6 0V3.5h6V7H9V5Z"/>'
        '<path d="m9 13 1.8 1.8 4.2-4.2"/>'
    ),
    "arrow-left": '<path d="M19.5 12h-15m6-6-6 6 6 6"/>',
    "arrow-up-right": '<path d="M6 18 18 6M8 6h10v10"/>',
    "link": (
        '<path d="m13.5 8.5 2.1-2.1a3.3 3.3 0 1 1 4.7 4.7l-4 4a3.3 3.3 0 0 1-4.7 0"/>'
        '<path d="m10.5 15.5-2.1 2.1a3.3 3.3 0 1 1-4.7-4.7l4-4a3.3 3.3 0 0 1 4.7 0"/>'
    ),
    "linkedin": (
        '<g fill="currentColor" stroke="none">'
        '<circle cx="5.6" cy="5.5" r="1.75"/>'
        '<path d="M4.15 8.6h2.9v11.1h-2.9Zm5.6 0h2.8v1.5c.8-1.16 1.97-1.75'
        ' 3.49-1.75 2.5 0 3.8 1.6 3.8 4.6v6.75h-2.9v-6.38c0-1.57-.65-2.37-1.95-2.37'
        '-1.46 0-2.34 1.02-2.34 2.59v6.16h-2.9Z"/></g>'
    ),
    "facebook": (
        '<path fill="currentColor" stroke="none" d="M13.55 20.6v-7.9h2.6l.43-3h-3.03V7.8'
        'c0-.88.27-1.5 1.52-1.5h1.62V3.62a19.5 19.5 0 0 0-2.39-.2c-2.45 0-4.09 1.48'
        '-4.09 4.15V9.7H7.5v3h2.71v7.9Z"/>'
    ),
}


def icon(name: str) -> str:
    """Render a decorative inline SVG using the adjacent text color."""
    return (
        '<svg class="site-icon" xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f'{ICONS[name]}</svg>'
    )
