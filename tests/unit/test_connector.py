import httpx

from openneuroindex.connectors.openneuro import OpenNeuroConnector


def test_inspect_uses_versioned_snapshot():
    def handler(request: httpx.Request) -> httpx.Response:
        body = request.read().decode()
        assert "snapshot(datasetId" in body and '"tag":"1.0.0"' in body.replace(" ", "")
        return httpx.Response(
            200,
            json={
                "data": {
                    "dataset": {"id": "ds000001", "name": "Root"},
                    "snapshot": {
                        "tag": "1.0.0",
                        "description": {"Name": "Versioned", "DatasetDOI": "10.x"},
                    },
                }
            },
        )

    connector = OpenNeuroConnector(httpx.Client(transport=httpx.MockTransport(handler)), endpoint="https://fixture/graphql")
    record = connector.inspect("ds000001", "1.0.0")
    assert record.title == "Versioned"
    assert record.doi == "10.x"
