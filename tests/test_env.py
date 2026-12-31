def test_tokenizers_is_compatible_with_chromadb():
    from tokenizers import Tokenizer
    assert hasattr(Tokenizer, "enable_truncation"), 'Run: python -m pip install "tokenizers>=0.21,<0.22"'


def test_python_version_is_supported():
    import sys
    assert sys.version_info[:2] in [(3, 11), (3, 12)]
