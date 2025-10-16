import pytest
from postgresql_anonymizer_masking_rules_generator import create_file


def test_create_file(tmp_path):
    expected_output = tmp_path / "sub" / "output.rules"
    assert not expected_output.exists()
    output = create_file(str(expected_output))
    assert output.exists()

def test_create_file_already_exists(tmp_path):
    expected_output = tmp_path / "sub" / "output.rules"
    expected_output.parent.mkdir(parents=True, exist_ok=True)
    expected_output.touch()
    with pytest.raises(FileExistsError, match=f"File {expected_output} already exists"):
        create_file(str(expected_output))
