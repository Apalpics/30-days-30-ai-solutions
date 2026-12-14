from finder.cli import main


def test_cli_prints_answer_and_sources(capsys):
    main(["--demo", "How long is the MBBS?"])
    out = capsys.readouterr().out
    assert "Mode: demo" in out
    assert "5 years" in out
    assert "Sources:" in out and "[1]" in out
