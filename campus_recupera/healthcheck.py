"""Local container readiness probe with the same fixed Host as public traffic."""
import os
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from .deployment import validate_public_origin


def main():
    origin = validate_public_origin(os.environ.get('DQ_PUBLIC_ORIGIN') or os.environ.get('RENDER_EXTERNAL_URL', ''), allow_local=os.environ.get('DQ_DEPLOY_MODE') == 'local')
    request = Request('http://127.0.0.1:'+os.environ.get('PORT', '8766')+'/health',
                      headers={'Host': urlsplit(origin).netloc})
    with urlopen(request, timeout=3) as response:
        if response.status != 200:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
