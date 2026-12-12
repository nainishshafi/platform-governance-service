"""Single source of truth for 'this value is a secret reference, not a secret'."""
SECRET_REF_PREFIXES = ("vault://", "aws-sm://", "ssm://", "eso://", "${", "{{")


def is_secret_reference(value: str) -> bool:
    return value.strip().startswith(SECRET_REF_PREFIXES)