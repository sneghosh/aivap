import math


def roi(total_benefits: float, total_investment: float) -> float:
    if total_investment == 0:
        return 0.0
    return (total_benefits - total_investment) / total_investment


def npv(cash_flows: list[float], discount_rate: float = 0.1) -> float:
    return sum(value / ((1 + discount_rate) ** index) for index, value in enumerate(cash_flows))


def irr(cash_flows: list[float], guess: float = 0.1) -> float:
    rate = guess
    for _ in range(100):
        value = sum(flow / ((1 + rate) ** idx) for idx, flow in enumerate(cash_flows))
        derivative = sum(-idx * flow / ((1 + rate) ** (idx + 1)) for idx, flow in enumerate(cash_flows))
        if abs(derivative) < 1e-9:
            break
        next_rate = rate - value / derivative
        if not math.isfinite(next_rate) or next_rate <= -0.99:
            return 0.0
        if abs(next_rate - rate) < 1e-7:
            return next_rate
        rate = next_rate
    return rate


def payback_period(cash_flows: list[float]) -> float:
    cumulative = 0.0
    for index, flow in enumerate(cash_flows):
        previous = cumulative
        cumulative += flow
        if cumulative >= 0 and flow != 0:
            return max(index - 1, 0) + abs(previous) / flow
    return float("inf")


def llm_cost(prompt_tokens: int, completion_tokens: int, users: int, daily_requests: int,
             prompt_per_1k: float, completion_per_1k: float, growth: float,
             peak_multiplier: float, days: int = 365) -> float:
    prompt_cost = prompt_tokens / 1000 * prompt_per_1k
    completion_cost = completion_tokens / 1000 * completion_per_1k
    daily = (prompt_cost + completion_cost) * users * daily_requests * peak_multiplier
    return daily * days * (1 + growth)


def recommendation(roi_value: float, npv_value: float, payback: float, risk: float, adoption: float) -> tuple[str, str]:
    if roi_value > 1 and npv_value > 0 and payback <= 2.5 and risk < 2_000_000 and adoption >= 0.6:
        return "Green", "Scale aggressively with executive sponsorship and portfolio governance."
    if roi_value >= 0.25 and npv_value >= 0 and payback <= 4:
        return "Amber", "Proceed with a phased rollout, targeted mitigations, and value tracking."
    return "Red", "Reassess investment scope, adoption readiness, and risk exposure before scaling."
