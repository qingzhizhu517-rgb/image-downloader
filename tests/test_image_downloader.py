"""Tests for image downloader utility functions."""

import json
import os

import pytest

from image_downloader import load_api_key, save_api_key, CONFIG_PATH


@pytest.fixture
def clean_config():
    """Remove config.json before and after test."""
    if os.path.exists(CONFIG_PATH):
        os.remove(CONFIG_PATH)
    yield
    if os.path.exists(CONFIG_PATH):
        os.remove(CONFIG_PATH)


def test_save_and_load_api_key(clean_config):
    save_api_key("test-key-123")
    assert load_api_key() == "test-key-123"


def test_load_api_key_no_file(clean_config):
    assert load_api_key() == ""


def test_save_overwrites_existing(clean_config):
    save_api_key("first-key")
    save_api_key("second-key")
    assert load_api_key() == "second-key"


from image_downloader import sanitize_filename, generate_filenames, parse_input_lines


def test_sanitize_removes_illegal_chars():
    assert sanitize_filename('file:name.jpg') == 'filename.jpg'
    assert sanitize_filename('a/b\\c*d?e"f<g>h|i') == 'abcdefghi'


def test_sanitize_no_illegal_chars():
    assert sanitize_filename('cat.jpg') == 'cat.jpg'


def test_generate_single_filename_no_extension():
    result = generate_filenames('cat', 1)
    assert result == ['cat.jpg']


def test_generate_single_filename_with_extension():
    result = generate_filenames('cat.png', 1)
    assert result == ['cat.png']


def test_generate_multiple_filenames():
    result = generate_filenames('cat.jpg', 3)
    assert result == ['cat_1.jpg', 'cat_2.jpg', 'cat_3.jpg']


def test_generate_multiple_no_extension():
    result = generate_filenames('dog', 2)
    assert result == ['dog_1.jpg', 'dog_2.jpg']


def test_generate_filenames_sanitizes_input():
    result = generate_filenames('a:b*c.jpg', 1)
    assert result == ['abc.jpg']


def test_parse_input_lines_basic():
    assert parse_input_lines('cat\ndog\nrabbit') == ['cat', 'dog', 'rabbit']


def test_parse_input_lines_skips_empty():
    assert parse_input_lines('cat\n\n\ndog\n\n') == ['cat', 'dog']


def test_parse_input_lines_strips_whitespace():
    assert parse_input_lines('  cat  \n  dog  ') == ['cat', 'dog']


def test_parse_input_lines_comma_separated():
    assert parse_input_lines('cat,dog,rabbit') == ['cat', 'dog', 'rabbit']


def test_parse_input_lines_comma_with_spaces():
    assert parse_input_lines('cat, dog, rabbit') == ['cat', 'dog', 'rabbit']


def test_parse_input_lines_mixed_separators():
    text = 'cat, dog\nrabbit\nbird, fish'
    result = parse_input_lines(text)
    assert result == ['cat', 'dog', 'rabbit', 'bird', 'fish']
