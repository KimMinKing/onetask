from pathlib import Path
from types import SimpleNamespace
import json

from word_images import image_path_for, verified_image
from word_pair_migration import HSK126_CATALOG
from routers.words import _word_with_card


def test_shifted_hsk4_image_is_matched_by_word_identity(tmp_path: Path):
    word = SimpleNamespace(id=393, hsk_level=4, chinese="底", pinyin="dǐ",
                           meaning="바닥, 밑", example_zh="行李箱放在床底下了。",
                           image_path="test_output/hsk4/word_393.webp")
    old_image = tmp_path / "hsk4" / "word_392.webp"
    old_image.parent.mkdir()
    old_image.write_bytes(b"verified old image")

    path, version = verified_image(word, tmp_path)
    assert path == "test_output/hsk4/word_392.webp"
    assert version

    word.example_zh = "다른 단어의 예문"
    assert verified_image(word, tmp_path) == (None, None)


def test_new_image_filename_tracks_content_and_cache_version(tmp_path: Path):
    word = SimpleNamespace(id=5000, hsk_level=5, chinese="学习", pinyin="xuéxí",
                           meaning="공부하다", example_zh="我学习中文。")
    word.image_path = image_path_for(word.hsk_level, word.id, word.chinese,
                                     word.pinyin, word.meaning, word.example_zh)
    image = tmp_path / word.image_path.removeprefix("test_output/")
    image.parent.mkdir()
    image.write_bytes(b"first")
    path, version = verified_image(word, tmp_path)
    assert path == word.image_path
    image.write_bytes(b"updated image content")
    assert verified_image(word, tmp_path)[1] != version

    word.meaning = "다른 뜻"
    assert verified_image(word, tmp_path) == (None, None)


def test_pinyin_correction_keeps_same_word_image(tmp_path: Path):
    pair = next(row for row in json.loads(HSK126_CATALOG.read_text(encoding="utf-8"))
                if row["id"] == 2426)
    word = SimpleNamespace(**{**pair, "image_path": "test_output/hsk6/word_2426.webp"})
    image = tmp_path / "hsk6" / "word_2426.webp"
    image.parent.mkdir()
    image.write_bytes(b"original image")
    assert verified_image(word, tmp_path)[0] == "test_output/hsk6/word_2426.webp"
    word.example_zh = "different sentence"
    assert verified_image(word, tmp_path) == (None, None)


def test_missing_example_pinyin_does_not_hide_verified_image(monkeypatch, tmp_path: Path):
    pair = next(row for row in json.loads(HSK126_CATALOG.read_text(encoding="utf-8"))
                if row["id"] == 2426)
    from models import Word
    word = Word(id=pair["id"], hsk_level=pair["hsk_level"],
                chinese=pair["chinese"], pinyin=pair["source_pinyin"],
                meaning=pair["meaning"], example_zh=pair["example_zh"],
                example_ko=pair["example_ko"], example_pinyin=None,
                image_path="test_output/hsk6/word_2426.webp")
    image = tmp_path / "hsk6" / "word_2426.webp"
    image.parent.mkdir()
    image.write_bytes(b"original image")
    monkeypatch.setattr("routers.words.verified_image",
                        lambda current: verified_image(current, tmp_path))
    card = _word_with_card(word, None)
    assert card["pinyin"] == pair["pinyin"]
    assert card["example_pinyin"] == pair["example_pinyin"]
    assert card["image_path"] == "test_output/hsk6/word_2426.webp"


def test_replaced_chinese_example_still_hides_old_image(monkeypatch):
    pair = next(row for row in json.loads(HSK126_CATALOG.read_text(encoding="utf-8"))
                if row["id"] == 4773)
    from models import Word
    word = Word(id=pair["id"], hsk_level=pair["hsk_level"],
                chinese=pair["chinese"], pinyin=pair["pinyin"],
                meaning=pair["meaning"], example_zh="old sentence",
                example_ko="old translation", example_pinyin=None,
                image_path="test_output/hsk1/old.webp")
    monkeypatch.setattr("routers.words.verified_image",
                        lambda _word: ("old.webp", "1"))
    assert _word_with_card(word, None)["image_path"] is None
