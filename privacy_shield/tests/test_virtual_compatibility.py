"""Regression coverage for virtual fields across Frappe v15 validators."""
import ast
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import frappe
from frappe.utils.safe_exec import get_python_builtins, safe_eval
from privacy_shield import install
from privacy_shield.masking import mask_number, virtual_expression
from privacy_shield.registry import DISPLAY_FIELDS


class VirtualCompatibilityTests(unittest.TestCase):
    def test_all_registered_sources_with_restricted_evaluator(self):
        values = [None, "", "   ", "---", "+91 (98765) 43210", "123/456",
                  "call 12345", "????", "123\n456"]
        values += ["1" * count for count in range(1, 18)]
        for mapping in DISPLAY_FIELDS.values():
            for source in mapping:
                expression = virtual_expression(source)
                self.assertFalse(any(isinstance(node, (ast.Lambda, ast.NamedExpr))
                                     for node in ast.walk(ast.parse(expression, mode="eval"))))
                for value in values:
                    with self.subTest(source=source, value=value):
                        document = {source: value}
                        result = safe_eval(
                            expression,
                            eval_globals={**get_python_builtins(), "_getiter_": iter},
                            eval_locals={"doc": document},
                        )
                        self.assertEqual(result, mask_number(value))
                        self.assertEqual(document, {source: value})

    def test_existing_owned_virtual_fields_receive_updated_options(self):
        legacy = "(lambda v: v)(doc.get('phone'))"
        def get_field(name):
            return SimpleNamespace(is_virtual=1, permlevel=0, options=legacy)
        meta = SimpleNamespace(has_field=lambda name: True, get_field=get_field)
        db = SimpleNamespace(exists=lambda *args: True,
                             get_value=lambda *args: "Privacy Shield")
        with patch.object(frappe, "db", db), patch.object(frappe, "get_meta", return_value=meta), \
             patch("frappe.custom.doctype.custom_field.custom_field.create_custom_fields") as create:
            install.sync_available_fields()
            first = create.call_args
            install.sync_available_fields()
            self.assertEqual(create.call_args, first)
        self.assertEqual(first.kwargs, {"update": True})
        fields = first.args[0]
        for doctype, mapping in DISPLAY_FIELDS.items():
            for source, target in mapping.items():
                field = next(row for row in fields[doctype] if row["fieldname"] == target)
                self.assertEqual(field["options"], virtual_expression(source))
                self.assertNotEqual(field["options"], legacy)
