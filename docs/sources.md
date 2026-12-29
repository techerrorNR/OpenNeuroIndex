# Sources

OpenNeuroIndex currently implements a read-only OpenNeuro connector against the documented GraphQL API:

- API examples: https://docs.openneuro.org/api.html
- General policy and metadata reuse: https://docs.openneuro.org/policy/general.html
- User guide and versioned snapshots: https://docs.openneuro.org/user_guide.html

The connector uses `dataset(id)` for the dataset identity, `snapshot(datasetId, tag)` for a published version, and `snapshot.files(recursive: true)` for the versioned file tree. The catalogue stores public metadata only. Raw recordings, credentials, signed URLs, and participant-level records are out of scope.
