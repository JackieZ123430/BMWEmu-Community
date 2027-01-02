"""Native desktop front end for BMWEmu."""
VERSION = '0.1.1'
COPYRIGHT = '© 2027 JackieZ123430'
LICENSE_NAME = 'PolyForm Noncommercial 1.0.0'


def license_text(root):
    """Show the same notices and terms distributed in each desktop archive."""
    return '\n\n'.join((root / name).read_text(encoding='utf-8').rstrip()
                       for name in ('NOTICE', 'LICENSE'))
