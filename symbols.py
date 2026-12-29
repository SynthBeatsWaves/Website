"""Small interface glyphs shared by the static pages."""

paths = {
    "heart": '<path d="M12 21 3.6 12.5C-1 6 6 0 12 6c6-6 13 .1 8.4 6.5Z"/>',
    "dots": '<g fill="currentColor" stroke="none"><circle cx="5" cy="12" r="1.9"/><circle cx="12" cy="12" r="1.9"/><circle cx="19" cy="12" r="1.9"/></g>',
    "repeat": '<path d="M3 11V9a4 4 0 0 1 4-4h13m-3-3 3 3-3 3M21 13v2a4 4 0 0 1-4 4H4m3-3-3 3 3 3"/>',
    "shuffle": '<path d="M3 6h2c5 0 8 12 13 12h3m-3-3 3 3-3 3M3 18h2c2 0 3-1 5-4m4-5c1.5-2 2-3 4-3h3m-3-3 3 3-3 3"/>',
    "share": '<path d="M12 15V2m-4 4 4-4 4 4M6 10H4v11h16V10h-2"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21v-2a7 6 0 0 1 14 0v2M16 4a4 4 0 0 1 0 8m2 2q4 1 4 7"/>',
    "play": '<path fill="currentColor" stroke="none" d="M6 4.6a1.6 1.6 0 0 1 2.4-1.4l12 7.4a1.6 1.6 0 0 1 0 2.8l-12 7.4A1.6 1.6 0 0 1 6 19.4Z"/>',
    "pause": '<rect fill="currentColor" stroke="none" x="5" y="4" width="5" height="16" rx="1"/><rect fill="currentColor" stroke="none" x="14" y="4" width="5" height="16" rx="1"/>',
    "prev": '<path fill="currentColor" d="M18.5 5 8 12l10.5 7Z"/><path stroke-width="2.6" d="M5.5 5v14"/>',
    "next": '<path fill="currentColor" d="m5.5 5 10.5 7-10.5 7Z"/><path stroke-width="2.6" d="M18.5 5v14"/>',
    "sound": '<path d="M11 4 6 9H2v6h4l5 5zM15 8a6 6 0 0 1 0 8m3-11a10 10 0 0 1 0 14"/>',
    "silent": '<path d="M11 4 6 9H2v6h4l5 5zM16 10l5 5m0-5-5 5"/>',
    "download": '<path d="M12 3v12m-4-4 4 4 4-4M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "close": '<path d="m5 5 14 14M19 5 5 19"/>',
    "list": '<path d="M4 6h16M4 11h10M4 16h7"/><path fill="currentColor" d="m16 14 5 3-5 3z"/>',
    "wave": '<path d="M2 11v2m4-6v10m4-14v18m4-15v12m4-9v6m4-4v2" />',
    "expand": '<path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5"/>',
    "music": '<path d="M9 17V5l12-2v12M9 9l12-2"/><ellipse cx="5.5" cy="17.5" rx="3.5" ry="3"/><ellipse cx="17.5" cy="15.5" rx="3.5" ry="3"/>',
    "library": '<path d="M4 4v16M9 4v16m5-15 5 15" stroke-width="2.5"/>',
    "search": '<circle cx="10" cy="10" r="7"/><path d="m15.5 15.5 5 5"/>',
    "check": '<path d="m5 12 4 4 10-10"/>',
    "copy": '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v9a1 1 0 0 0 1 1h1"/>',
    "disc": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/><path d="M6.5 12A5.5 5.5 0 0 1 12 6.5M17.5 12a5.5 5.5 0 0 1-5.5 5.5"/>',
    "book": '<path d="M12 6c-3-2-6-2-10-2v14c4 0 7 0 10 2 3-2 6-2 10-2V4c-4 0-7 0-10 2v14"/>',
    "discord": '<path fill="currentColor" stroke="none" fill-rule="evenodd" d="M20 4.7a19 19 0 0 0-4.8-1.5l-.6 1.3c-1.8-.2-3.4-.2-5.2 0l-.6-1.3A19 19 0 0 0 4 4.7C1 9 .3 13.4.6 17.2a19.7 19.7 0 0 0 6 3.2l1.2-2c-.9-.4-1.6-.8-2.3-1.3l.5-.4c3.9 1.8 8.1 1.8 12 0l.5.4c-.7.5-1.4.9-2.3 1.3l1.2 2a19.7 19.7 0 0 0 6-3.2c.3-3.8-.4-8.2-3.4-12.5ZM8.2 14.9a2 2.35 0 1 1 .01 0Zm7.6 0a2 2.35 0 1 1 .01 0Z"/>',
    "youtube": '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9v6l5-3z" fill="currentColor" stroke="none"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.6" r=".7" fill="currentColor"/>',
    "threads": '<path d="M20.5 8C19 4 16.4 2.4 12 2.4c-5.4 0-8.4 3.7-8.4 9.6 0 6 3 9.6 8.5 9.6 4.7 0 7.8-2.3 7.8-5.7 0-3.1-2.7-5-6.9-5-3.6 0-5.1 1.3-5.1 3.1 0 1.6 1.4 2.9 3.5 2.9 2.7 0 4.1-2.1 4.1-5.4 0-2.8-1.3-4.5-3.9-4.5-1.6 0-2.8.6-3.5 1.8"/>',
    "x": '<path d="M3 3h5l13 18h-5zM4 21l6.5-8M14 10l6-7"/>'
}

def icon(name):
    return f'<svg class="ico" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><use href="#ic-{name}"/></svg>'

sprite = '<svg xmlns="http://www.w3.org/2000/svg" class="sprite" aria-hidden="true"><defs>' + ''.join(
    f'<symbol id="ic-{name}" viewBox="0 0 24 24">{svg}</symbol>' for name,svg in paths.items()
) + '</defs></svg>'
