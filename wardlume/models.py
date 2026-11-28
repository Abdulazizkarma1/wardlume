"""Production model entry points for the modeller."""


def get_scorecard(income_group=None):
    raise NotImplementedError("The production scorecard is pending.")


def get_drivers():
    raise NotImplementedError("The production driver model is pending.")


def run_stress_test(shock_scale, strain_threshold, country_ids=None):
    raise NotImplementedError("The production stress test is pending.")


def get_waste_lens(country_id=None):
    raise NotImplementedError("The production waste model is pending.")


def run_simulation(country_id, levers):
    raise NotImplementedError("The production scenario model is pending.")
