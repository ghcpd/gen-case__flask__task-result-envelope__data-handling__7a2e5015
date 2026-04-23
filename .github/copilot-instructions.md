# Workflow

The environment variable `DEPS_IMAGE` contains the Docker image with all dependencies pre-installed.
**All project code and tests MUST run inside this container:**

```bash
docker run --rm -v "$(pwd):/repo" -w /repo "$DEPS_IMAGE" python3 -m pytest tests/test_json.py::test_jsonify_aware_datetimes[tz0] tests/test_json.py::test_jsonify_aware_datetimes[tz1] tests/test_json.py::test_jsonify_aware_datetimes[tz2] tests/test_json.py::test_jsonify_datetime[value0] tests/test_json.py::test_jsonify_datetime[value1] tests/test_json.py::test_tojson_filter -xvs
```

Do NOT `pip install` on the host — the container already has everything.
Make sure all tests passed after making changes.
