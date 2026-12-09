import os


def get_env_variable(variable_name, default_value=None):
    value = os.environ.get(variable_name, default_value)
    if value is None:
        raise Exception(
            f'Set the {variable_name} environment variable'
        )
    return value


def parse_comma_sep_str_to_list(data):
    return [item.strip() for item in data.split(',') if item.strip()]
