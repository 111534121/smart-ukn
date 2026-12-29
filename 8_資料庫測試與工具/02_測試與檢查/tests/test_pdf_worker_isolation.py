import subprocess
from types import SimpleNamespace
import pytest
from secure_docs.pages import load_pages, DocError

@pytest.mark.parametrize('failure', ['exit', 'timeout'])
def test_pdf_worker_failure_is_reported(monkeypatch, failure):
    def run(*args, **kwargs):
        assert kwargs['timeout'] == 60
        if failure == 'timeout':
            raise subprocess.TimeoutExpired(args[0], 60)
        return SimpleNamespace(returncode=1, stdout=b'', stderr=b'native failure')
    monkeypatch.setattr(subprocess, 'run', run)
    with pytest.raises(DocError, match='PDF'):
        load_pages(b'%PDF-invalid', 'pdf', with_text=False)
