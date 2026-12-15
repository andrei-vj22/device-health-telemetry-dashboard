
# ==========================================
# DEVICE HEALTH THRESHOLD MONITORING
# ==========================================

import math


# ==========================================
# DEFAULT THRESHOLD CONFIGURATION
# ==========================================

DEFAULT_THRESHOLDS = {
    "cpu_usage": {
        "warning": 70,
        "critical": 90
    },

    "memory_usage": {
        "warning": 75,
        "critical": 90
    }
}


# ==========================================
# VALIDATE TELEMETRY VALUES
# ==========================================

def get_valid_metric(value):
    """
    Convert telemetry values into valid numeric metrics.
    Returns None when the value is unavailable or invalid.
    """

    if value is None or isinstance(value, bool):
        return None

    try:
        value = float(value)

        if not math.isfinite(value):
            return None

        if not 0 <= value <= 100:
            return None

        return value

    except (ValueError, TypeError):
        return None


# ==========================================
# CHECK INDIVIDUAL METRIC
# ==========================================

def evaluate_metric(metric_name, value, thresholds):
    """
    Evaluate a device metric against warning
    and critical thresholds.
    """

    metric_value = get_valid_metric(value)

    if metric_value is None:
        return None

    warning_limit = thresholds["warning"]
    critical_limit = thresholds["critical"]

    display_name = metric_name.replace("_", " ").title()

    if metric_value >= critical_limit:

        return (
            f"[CRITICAL] {display_name} is at "
            f"{metric_value:.2f}%. "
            f"Critical threshold: {critical_limit}%."
        )

    elif metric_value >= warning_limit:

        return (
            f"[WARNING] {display_name} is at "
            f"{metric_value:.2f}%. "
            f"Warning threshold: {warning_limit}%."
        )

    return None


# ==========================================
# MAIN THRESHOLD MONITORING FUNCTION
# ==========================================

def check_thresholds(telemetry, custom_thresholds=None):
    """
    Check available device telemetry against
    configured warning and critical thresholds.

    Returns a list of alert messages.

    Missing metrics are skipped independently.
    """

    if not isinstance(telemetry, dict):
        return []

    thresholds = custom_thresholds or DEFAULT_THRESHOLDS

    alerts = []

    for metric_name, limits in thresholds.items():

        if metric_name not in telemetry:
            continue

        if not isinstance(limits, dict):
            continue

        try:
            warning = float(limits["warning"])
            critical = float(limits["critical"])

            if (
                not math.isfinite(warning)
                or not math.isfinite(critical)
                or not 0 <= warning < critical <= 100
            ):
                continue

        except (KeyError, TypeError, ValueError):
            continue

        alert = evaluate_metric(
            metric_name,
            telemetry.get(metric_name),
            {
                "warning": warning,
                "critical": critical
            }
        )

        if alert:
            alerts.append(alert)

    return alerts


