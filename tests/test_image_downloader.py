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
