# Reverse geocoding regression tests

Use Python 3.12 with pytest, requests, six, Django, python-dateutil,
requests-oauthlib and redis installed. Make this checkout importable as `htk`
(for example, clone it into a directory named `htk` and put its parent on
`PYTHONPATH`). No provider credentials, database or network calls are required.

```sh
PYTHONPATH=.. pytest -c /dev/null -p no:django -p no:cacheprovider tests/test_mapbox_geocode.py -q
```

The explicit configuration isolates these focused tests from a consuming
application's pytest/Django configuration when the toolkit is a submodule.
