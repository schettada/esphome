#!/usr/bin/env python3
"""Regression checks for CI's local package staging (stdlib only)."""
from pathlib import Path
import unittest

from prepare import rewrite_self_packages


class PackageTests(unittest.TestCase):
    rel = Path("devices/aquasure.yaml")
    paths = {Path("water-softener.yaml"), Path("common.yaml")}

    def rewrite(self, text):
        return rewrite_self_packages(text, self.rel, self.paths)

    def test_remote_mapping_and_shorthand(self):
        source = """packages:
  common: github://schettada/esphome/common.yaml
  # water_softener: github://schettada/esphome/water-softener.yaml
  water_softener:
    url: https://github.com/schettada/esphome
    file: water-softener.yaml
    ref: main
    refresh: always

esphome:
  name: aquasure-water-softener
"""
        expected = """packages:
  common: !include ../common.yaml
  # water_softener: github://schettada/esphome/water-softener.yaml
  water_softener: !include ../water-softener.yaml

esphome:
  name: aquasure-water-softener
"""
        self.assertEqual(self.rewrite(source), expected)

    def test_field_order_and_comments(self):
        source = """packages:
  softener: # package comment
    refresh: "always"
    file: 'water-softener.yaml'
    url: "https://github.com/schettada/esphome.git"
    ref: main # default branch
  third_party:
    url: https://github.com/another/repo
    file: config.yaml
"""
        expected = """packages:
  softener: !include ../water-softener.yaml # package comment
  third_party:
    url: https://github.com/another/repo
    file: config.yaml
"""
        self.assertEqual(self.rewrite(source), expected)

    def test_unsupported_remote_mappings(self):
        template = """packages:
  softener:
    url: https://github.com/schettada/esphome
    file: {}
    ref: {}
    refresh: {}
{}"""
        for file, ref, refresh, extra in [
            ("water-softener.yaml", "dev", "always", ""),
            ("water-softener.yaml", "main", "1d", ""),
            ("missing.yaml", "main", "always", ""),
            ("../water-softener.yaml", "main", "always", ""),
            ("/water-softener.yaml", "main", "always", ""),
            ("water-softener.yaml", "main", "always", "    vars:\n      foo: bar\n"),
        ]:
            with self.subTest(file=file, ref=ref, refresh=refresh, extra=extra):
                with self.assertRaises(SystemExit):
                    self.rewrite(template.format(file, ref, refresh, extra))

    def test_unsupported_inline_and_scalar_refs(self):
        for source in [
            "packages:\n  softener: github://schettada/esphome/water-softener.yaml@dev\n",
            "packages:\n  softener: {url: https://github.com/schettada/esphome, file: water-softener.yaml}\n",
        ]:
            with self.subTest(source=source):
                with self.assertRaises(SystemExit):
                    self.rewrite(source)

    def test_external_mapping_untouched(self):
        source = """packages:
  third_party:
    url: https://github.com/another/repo
    file: config.yaml
    ref: dev
"""
        self.assertEqual(self.rewrite(source), source)


if __name__ == "__main__":
    unittest.main()
