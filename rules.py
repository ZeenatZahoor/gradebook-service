from errors import ValidationError


def ensure_weight_fits(existing_weights, new_weight):
    total = sum(existing_weights) + new_weight
    if total > 100 + 1e-9:
        raise ValidationError(f"weight: total would be {total}, which is more than 100")
