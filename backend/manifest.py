"""Stremio manifest definition."""

MANIFEST = {
    'id': 'com.emergent.atmos4k',
    'version': '1.0.0',
    'name': 'Atmos 4K Only',
    'description': 'Stremio add-on that returns only 4K Dolby Atmos movie and TV streams through Real-Debrid',
    'resources': ['stream'],
    'types': ['movie', 'series'],
    'idPrefixes': ['tt'],
    'catalogs': [],
    'behaviorHints': {
        'configurable': False,
        'configurationRequired': False,
    },
}
