from functools import wraps

from django.shortcuts import redirect


def ensure_user_role(
    request,
    required_roles,
    *,
    set_active_role=None,
    allow_superuser=False,
    redirect_to='accounts:login',
):
    """Return redirect response when role access fails, else None."""
    if not request.user.is_authenticated:
        return redirect(redirect_to)

    allowed_roles = request.user.get_roles_list()
    has_role = any(role in allowed_roles for role in required_roles)
    if not has_role and not (allow_superuser and request.user.is_superuser):
        return redirect(redirect_to)

    if set_active_role:
        request.session['active_role'] = set_active_role

    return None


def role_required(
    *required_roles,
    set_active_role=None,
    allow_superuser=False,
    redirect_to='accounts:login',
):
    """Decorator factory for reusable role-based gate checks."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            denial = ensure_user_role(
                request,
                required_roles,
                set_active_role=set_active_role,
                allow_superuser=allow_superuser,
                redirect_to=redirect_to,
            )
            if denial:
                return denial
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# ── Convenience single-role decorators ───────────────────────────────────────
# Simple role gates with no extra profile logic live here.
# Gates that need profile checks (supplier status, distributor global-pricing
# gate) live in their own app's views.py but are re-exported here so callers
# have one consistent import location: accounts.decorators.

admin_required     = role_required('admin',     set_active_role='admin',     allow_superuser=True)
stockist_required  = role_required('stockist',  set_active_role='stockist')
wholesaler_required = role_required('wholesaler', set_active_role='wholesaler')
customer_required  = role_required('customer',  set_active_role='customer')


def supplier_required(view_func):
    """Gate: supplier role + approved status.
    Re-exported from suppliers.views — import from here, not from there.
    """
    from suppliers.views import supplier_required as _sr
    return _sr(view_func)


def distributor_required(view_func):
    """Gate: distributor (Marketplace/shop) role + active status + global pricing.
    Re-exported from distributors.views — import from here, not from there.
    """
    from distributors.views import distributor_required as _dr
    return _dr(view_func)
