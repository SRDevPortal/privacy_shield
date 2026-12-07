# Privacy Shield

## 0.1.1: Frappe v15 virtual-field compatibility

Virtual masking expressions no longer use lambdas or assignment expressions.
Frappe 15.118.0 rejects lambdas during document serialization; older validators
such as 15.79.0 do not. The expression uses the restricted evaluator builtins
and keeps the original phone fields unchanged.

Deploy this release to each bench that serves International, Domestic, Bharat,
and Eternity. Run `bench --site <site-name> migrate` for every installed site:
the existing after-migrate hook updates the saved Custom Field options, including
fields created by 0.1.0. Deploying code alone does not replace database options.
Do not reinstall the app or disable Frappe's expression validation.

Verify Contact serialization and the WA Chat Hub sidebar after each site update.
This release targets the virtual-expression failure; it is not a certification
of every integration or future Frappe release. Validate older deployed runtimes
before production rollout.

Run the focused regression suite from the bench directory:

```sh
env/bin/python -m unittest privacy_shield.tests.test_foundation privacy_shield.tests.test_install privacy_shield.tests.test_virtual_compatibility
```
