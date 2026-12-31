from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import Mock

from server.server import did_change, did_open


class DiagnosticTests(IsolatedAsyncioTestCase):
    async def test_open_reports_existing_errors_and_change_clears_them(self):
        uri = "file:///example.http"
        document = SimpleNamespace(uri=uri, source="GET /\nBAD /")
        params = SimpleNamespace(text_document=SimpleNamespace(uri=uri))
        ls = Mock()
        ls.workspace.get_document.return_value = document

        await did_open(ls, params)
        ls.publish_diagnostics.assert_called_once()
        published_uri, diagnostics = ls.publish_diagnostics.call_args.args
        self.assertEqual(published_uri, uri)
        self.assertEqual(len(diagnostics), 1)
        self.assertEqual(diagnostics[0].range.start.line, 1)

        document.source = "GET /\nPOST /"
        await did_change(ls, params)
        ls.publish_diagnostics.assert_called_with(uri, [])
