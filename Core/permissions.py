"""
COREENGINE ROLE-BASED ACCESS CONTROL

Central authorization engine for:
- Platform administrators
- Company administrators
- Managers
- Employees
- Security analysts

Includes:
- Permission definitions
- Role policies
- Company isolation
- Resource ownership
- Sensitive action controls
"""

import logging

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Iterable


logger = logging.getLogger("COREENGINE.PERMISSIONS")


# ============================================================
# USER ROLES
# ============================================================

class Role(str, Enum):

    PLATFORM_ADMIN = "platform_admin"

    COMPANY_ADMIN = "company_admin"

    MANAGER = "manager"

    EMPLOYEE = "employee"

    SECURITY_ANALYST = "security_analyst"


# ============================================================
# PERMISSION DEFINITIONS
# ============================================================

class Permission(str, Enum):

    # Platform administration
    PLATFORM_VIEW = "platform:view"
    PLATFORM_MANAGE = "platform:manage"
    PLATFORM_SETTINGS = "platform:settings"

    # Company management
    COMPANY_VIEW = "company:view"
    COMPANY_CREATE = "company:create"
    COMPANY_UPDATE = "company:update"
    COMPANY_DELETE = "company:delete"
    COMPANY_SETTINGS = "company:settings"

    # User and employee management
    USER_VIEW = "user:view"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DISABLE = "user:disable"
    USER_DELETE = "user:delete"
    USER_ASSIGN_ROLE = "user:assign_role"

    # Customer management
    CUSTOMER_VIEW = "customer:view"
    CUSTOMER_CREATE = "customer:create"
    CUSTOMER_UPDATE = "customer:update"
    CUSTOMER_DELETE = "customer:delete"

    # Supplier management
    SUPPLIER_VIEW = "supplier:view"
    SUPPLIER_CREATE = "supplier:create"
    SUPPLIER_UPDATE = "supplier:update"
    SUPPLIER_DELETE = "supplier:delete"

    # Inventory management
    INVENTORY_VIEW = "inventory:view"
    INVENTORY_CREATE = "inventory:create"
    INVENTORY_UPDATE = "inventory:update"
    INVENTORY_DELETE = "inventory:delete"
    INVENTORY_ADJUST = "inventory:adjust"

    # Orders
    ORDER_VIEW = "order:view"
    ORDER_CREATE = "order:create"
    ORDER_UPDATE = "order:update"
    ORDER_CANCEL = "order:cancel"
    ORDER_APPROVE = "order:approve"

    # Financial operations
    FINANCE_VIEW = "finance:view"
    INVOICE_CREATE = "invoice:create"
    INVOICE_UPDATE = "invoice:update"
    PAYMENT_PROCESS = "payment:process"
    PAYMENT_REFUND = "payment:refund"
    FINANCE_EXPORT = "finance:export"
    PAYROLL_VIEW = "payroll:view"
    PAYROLL_MANAGE = "payroll:manage"

    # Business automation
    AUTOMATION_VIEW = "automation:view"
    AUTOMATION_CREATE = "automation:create"
    AUTOMATION_UPDATE = "automation:update"
    AUTOMATION_EXECUTE = "automation:execute"

    # Reporting
    REPORT_VIEW = "report:view"
    REPORT_CREATE = "report:create"
    REPORT_EXPORT = "report:export"

    # Integrations
    INTEGRATION_VIEW = "integration:view"
    INTEGRATION_MANAGE = "integration:manage"

    # COREGUARD
    SECURITY_VIEW = "security:view"
    SECURITY_ALERTS = "security:alerts"
    SECURITY_INVESTIGATE = "security:investigate"
    SECURITY_CONFIGURE = "security:configure"
    SECURITY_RESPOND = "security:respond"
    SECURITY_AUDIT_VIEW = "security:audit_view"

    # Audit records
    AUDIT_VIEW = "audit:view"

    # Backup and recovery
    BACKUP_VIEW = "backup:view"
    BACKUP_CREATE = "backup:create"
    BACKUP_RESTORE = "backup:restore"
# ============================================================
# ROLE PERMISSION POLICIES
# ============================================================

PLATFORM_ADMIN_PERMISSIONS = frozenset(Permission)


COMPANY_ADMIN_PERMISSIONS = frozenset({

    # Company
    Permission.COMPANY_VIEW,
    Permission.COMPANY_UPDATE,
    Permission.COMPANY_SETTINGS,

    # Users
    Permission.USER_VIEW,
    Permission.USER_CREATE,
    Permission.USER_UPDATE,
    Permission.USER_DISABLE,
    Permission.USER_ASSIGN_ROLE,

    # Customers
    Permission.CUSTOMER_VIEW,
    Permission.CUSTOMER_CREATE,
    Permission.CUSTOMER_UPDATE,
    Permission.CUSTOMER_DELETE,

    # Suppliers
    Permission.SUPPLIER_VIEW,
    Permission.SUPPLIER_CREATE,
    Permission.SUPPLIER_UPDATE,
    Permission.SUPPLIER_DELETE,

    # Inventory
    Permission.INVENTORY_VIEW,
    Permission.INVENTORY_CREATE,
    Permission.INVENTORY_UPDATE,
    Permission.INVENTORY_DELETE,
    Permission.INVENTORY_ADJUST,

    # Orders
    Permission.ORDER_VIEW,
    Permission.ORDER_CREATE,
    Permission.ORDER_UPDATE,
    Permission.ORDER_CANCEL,
    Permission.ORDER_APPROVE,

    # Finance
    Permission.FINANCE_VIEW,
    Permission.INVOICE_CREATE,
    Permission.INVOICE_UPDATE,
    Permission.PAYMENT_PROCESS,
    Permission.PAYMENT_REFUND,
    Permission.FINANCE_EXPORT,
    Permission.PAYROLL_VIEW,
    Permission.PAYROLL_MANAGE,

    # Automation
    Permission.AUTOMATION_VIEW,
    Permission.AUTOMATION_CREATE,
    Permission.AUTOMATION_UPDATE,
    Permission.AUTOMATION_EXECUTE,

    # Reports
    Permission.REPORT_VIEW,
    Permission.REPORT_CREATE,
    Permission.REPORT_EXPORT,

    # Integrations
    Permission.INTEGRATION_VIEW,
    Permission.INTEGRATION_MANAGE,

    # COREGUARD
    Permission.SECURITY_VIEW,
    Permission.SECURITY_ALERTS,
    Permission.SECURITY_INVESTIGATE,
    Permission.SECURITY_CONFIGURE,
    Permission.SECURITY_RESPOND,
    Permission.SECURITY_AUDIT_VIEW,

    # Auditing
    Permission.AUDIT_VIEW,

    # Backups
    Permission.BACKUP_VIEW,
    Permission.BACKUP_CREATE,
    Permission.BACKUP_RESTORE,
})


MANAGER_PERMISSIONS = frozenset({

    Permission.COMPANY_VIEW,

    Permission.USER_VIEW,

    Permission.CUSTOMER_VIEW,
    Permission.CUSTOMER_CREATE,
    Permission.CUSTOMER_UPDATE,

    Permission.SUPPLIER_VIEW,
    Permission.SUPPLIER_CREATE,
    Permission.SUPPLIER_UPDATE,

    Permission.INVENTORY_VIEW,
    Permission.INVENTORY_CREATE,
    Permission.INVENTORY_UPDATE,
    Permission.INVENTORY_ADJUST,

    Permission.ORDER_VIEW,
    Permission.ORDER_CREATE,
    Permission.ORDER_UPDATE,
    Permission.ORDER_CANCEL,
    Permission.ORDER_APPROVE,

    Permission.FINANCE_VIEW,
    Permission.INVOICE_CREATE,
    Permission.INVOICE_UPDATE,
    Permission.PAYMENT_PROCESS,

    Permission.AUTOMATION_VIEW,
    Permission.AUTOMATION_EXECUTE,

    Permission.REPORT_VIEW,
    Permission.REPORT_CREATE,

    Permission.SECURITY_VIEW,
    Permission.SECURITY_ALERTS,

    Permission.AUDIT_VIEW,

    Permission.BACKUP_VIEW,
})


EMPLOYEE_PERMISSIONS = frozenset({

    Permission.COMPANY_VIEW,

    Permission.CUSTOMER_VIEW,
    Permission.CUSTOMER_CREATE,
    Permission.CUSTOMER_UPDATE,

    Permission.SUPPLIER_VIEW,

    Permission.INVENTORY_VIEW,

    Permission.ORDER_VIEW,
    Permission.ORDER_CREATE,
    Permission.ORDER_UPDATE,

    Permission.AUTOMATION_VIEW,

    Permission.REPORT_VIEW,
})


SECURITY_ANALYST_PERMISSIONS = frozenset({

    Permission.COMPANY_VIEW,

    Permission.SECURITY_VIEW,
    Permission.SECURITY_ALERTS,
    Permission.SECURITY_INVESTIGATE,
    Permission.SECURITY_AUDIT_VIEW,
    Permission.SECURITY_RESPOND,

    Permission.AUDIT_VIEW,

    Permission.BACKUP_VIEW,
})


# ============================================================
# CENTRAL ROLE POLICY REGISTRY
# ============================================================

ROLE_PERMISSIONS = {

    Role.PLATFORM_ADMIN:
        PLATFORM_ADMIN_PERMISSIONS,

    Role.COMPANY_ADMIN:
        COMPANY_ADMIN_PERMISSIONS,

    Role.MANAGER:
        MANAGER_PERMISSIONS,

    Role.EMPLOYEE:
        EMPLOYEE_PERMISSIONS,

    Role.SECURITY_ANALYST:
        SECURITY_ANALYST_PERMISSIONS,
}


# ============================================================
# SENSITIVE PERMISSIONS
# ============================================================

SENSITIVE_PERMISSIONS = frozenset({

    Permission.COMPANY_DELETE,

    Permission.USER_DELETE,
    Permission.USER_ASSIGN_ROLE,

    Permission.PAYMENT_REFUND,
    Permission.PAYROLL_MANAGE,

    Permission.INTEGRATION_MANAGE,

    Permission.SECURITY_CONFIGURE,
    Permission.SECURITY_RESPOND,

    Permission.BACKUP_RESTORE,

})


# ============================================================
# ROLE NORMALIZATION
# ============================================================

def normalize_role(role):

    """
    Convert a role string or Role enum into a Role enum.

    Returns None for unknown roles.
    """

    if isinstance(role, Role):
        return role

    if not isinstance(role, str):
        return None

    try:
        return Role(role.strip().lower())

    except ValueError:
        return None


# ============================================================
# PERMISSION NORMALIZATION
# ============================================================

def normalize_permission(permission):

    """
    Convert a permission string or Permission enum
    into a Permission enum.

    Returns None for unknown permissions.
    """

    if isinstance(permission, Permission):
        return permission

    if not isinstance(permission, str):
        return None

    try:
        return Permission(permission.strip().lower())

    except ValueError:
        return None


# ============================================================
# ROLE POLICY LOOKUP
# ============================================================

def get_role_permissions(role):

    """
    Return the immutable permission set for a role.

    Unknown roles receive no permissions.
    """

    normalized_role = normalize_role(role)

    if normalized_role is None:
        return frozenset()

    return ROLE_PERMISSIONS.get(
        normalized_role,
        frozenset()
    )


# ============================================================
# PERMISSION POLICY CHECK
# ============================================================

def role_has_permission(role, permission):

    """
    Check whether a role includes a permission.

    IMPORTANT:
    This checks role authorization only.

    It does not establish company ownership,
    tenant isolation, or resource access.
    """

    normalized_permission = normalize_permission(
        permission
    )

    if normalized_permission is None:
        return False

    permissions = get_role_permissions(role)

    return normalized_permission in permissions
# ============================================================
# AUTHORIZATION EXCEPTIONS
# ============================================================

class AuthorizationError(Exception):
    """Raised when an authorization check fails."""


class InactiveUserError(AuthorizationError):
    """Raised when an inactive account attempts an operation."""


class CompanyAccessError(AuthorizationError):
    """Raised when a user accesses another company's data."""


# ============================================================
# AUTHENTICATED ACCESS CONTEXT
# ============================================================

@dataclass(frozen=True)
class AccessContext:

    """
    Trusted identity information for authorization checks.

    Build this context from an authenticated user record,
    not directly from unverified request parameters.
    """

    user_id: str

    role: Role

    company_id: Optional[str] = None

    is_active: bool = True

    def __post_init__(self):

        if not isinstance(self.user_id, str) or not self.user_id.strip():
            raise ValueError("A valid user ID is required.")

        normalized_role = normalize_role(self.role)

        if normalized_role is None:
            raise ValueError("Invalid user role.")

        object.__setattr__(
            self,
            "role",
            normalized_role
        )

        if self.company_id is not None:

            if not isinstance(self.company_id, str):
                raise ValueError("Company ID must be a string.")

            if not self.company_id.strip():
                raise ValueError("Company ID cannot be empty.")

        if not isinstance(self.is_active, bool):
            raise ValueError("is_active must be a boolean.")


# ============================================================
# ACTIVE USER VALIDATION
# ============================================================

def require_active_user(context: AccessContext):
    """
    Reject missing or inactive authorization contexts.
    """

    if not isinstance(context, AccessContext):
        raise AuthorizationError(
            "A valid authenticated access context is required."
        )

    if not context.is_active:
        raise InactiveUserError(
            "This account is inactive."
        )

    return True


# ============================================================
# COMPANY TENANT ISOLATION
# ============================================================

def has_company_access(
    context: AccessContext,
    resource_company_id: Optional[str],
    allow_platform_admin: bool = False
):
    """
    Determine whether a user can access a company's resources.

    Normal users must belong to the same company.

    Platform administrators can cross company boundaries
    only when allow_platform_admin is explicitly enabled.

    Missing company identifiers are denied.
    """

    try:
        require_active_user(context)

    except AuthorizationError:
        return False

    if not isinstance(resource_company_id, str):
        return False

    resource_company_id = resource_company_id.strip()

    if not resource_company_id:
        return False

    if (
        context.role == Role.PLATFORM_ADMIN
        and allow_platform_admin
    ):
        return True

    if context.company_id is None:
        return False

    return (
        context.company_id == resource_company_id
    )


def require_company_access(
    context: AccessContext,
    resource_company_id: Optional[str],
    allow_platform_admin: bool = False
):
    """
    Enforce company-level tenant isolation.

    Raises CompanyAccessError when access is denied.
    """

    require_active_user(context)

    if not has_company_access(
        context,
        resource_company_id,
        allow_platform_admin=allow_platform_admin
    ):

        logger.warning(
            "Company access denied for user %s",
            context.user_id
        )

        raise CompanyAccessError(
            "You are not authorized to access this company's data."
        )

    return True


# ============================================================
# COMPANY OWNERSHIP VALIDATION
# ============================================================

def same_company(
    first_company_id: Optional[str],
    second_company_id: Optional[str]
):
    """
    Compare two company identifiers safely.

    This does not grant access. It only compares identifiers.
    """

    if not isinstance(first_company_id, str):
        return False

    if not isinstance(second_company_id, str):
        return False

    first = first_company_id.strip()
    second = second_company_id.strip()

    if not first or not second:
        return False

    return first == second


# ============================================================
# PERMISSION ENFORCEMENT
# ============================================================

def has_permission(
    context: AccessContext,
    permission
):
    """
    Check whether an active user has a specific permission.

    This does not replace company isolation checks.
    """

    try:
        require_active_user(context)

    except AuthorizationError:
        return False

    return role_has_permission(
        context.role,
        permission
    )


def require_permission(
    context: AccessContext,
    permission
):
    """
    Require a permission or raise AuthorizationError.
    """

    require_active_user(context)

    normalized_permission = normalize_permission(
        permission
    )

    if normalized_permission is None:
        raise AuthorizationError(
            "Unknown permission requested."
        )

    if not has_permission(
        context,
        normalized_permission
    ):

        logger.warning(
            "Permission denied: user=%s permission=%s",
            context.user_id,
            normalized_permission.value
        )

        raise AuthorizationError(
            "You do not have permission to perform this operation."
        )

    return True


# ============================================================
# COMBINED PERMISSION AND COMPANY CHECK
# ============================================================

def require_company_permission(
    context: AccessContext,
    permission,
    resource_company_id: Optional[str],
    allow_platform_admin: bool = False
):
    """
    Require both:
    1. The requested role permission.
    2. Access to the resource's company.

    Both checks must pass.
    """

    require_active_user(context)

    require_permission(
        context,
        permission
    )

    require_company_access(
        context,
        resource_company_id,
        allow_platform_admin=allow_platform_admin
    )

    return True


# ============================================================
# RESOURCE OWNERSHIP CHECK
# ============================================================

def has_resource_access(
    context: AccessContext,
    resource_company_id: Optional[str],
    permission,
    resource_owner_id: Optional[str] = None,
    allow_platform_admin: bool = False,
    allow_owner_access: bool = False
):
    """
    Check permission and company ownership.

    Owner access is optional and never overrides company isolation.
    """

    if not has_permission(
        context,
        permission
    ):
        return False

    if not has_company_access(
        context,
        resource_company_id,
        allow_platform_admin=allow_platform_admin
    ):
        return False

    if allow_owner_access and resource_owner_id is not None:

        return (
            context.user_id == str(resource_owner_id)
            or context.role == Role.PLATFORM_ADMIN
        )

    return True


def require_resource_access(
    context: AccessContext,
    resource_company_id: Optional[str],
    permission,
    resource_owner_id: Optional[str] = None,
    allow_platform_admin: bool = False,
    allow_owner_access: bool = False
):
    """
    Enforce permission, company, and optional ownership checks.
    """

    require_active_user(context)

    if not has_resource_access(
        context=context,
        resource_company_id=resource_company_id,
        permission=permission,
        resource_owner_id=resource_owner_id,
        allow_platform_admin=allow_platform_admin,
        allow_owner_access=allow_owner_access
    ):

        logger.warning(
            "Resource access denied: user=%s permission=%s",
            context.user_id,
            permission
        )

        raise AuthorizationError(
            "You are not authorized to access this resource."
        )

    return True


# ============================================================
# SENSITIVE OPERATION IDENTIFICATION
# ============================================================

def is_sensitive_permission(permission):
    """
    Identify operations that should require additional
    approval, verification, or audit controls.
    """

    normalized_permission = normalize_permission(
        permission
    )

    if normalized_permission is None:
        return False

    return normalized_permission in SENSITIVE_PERMISSIONS


# ============================================================
# ROLE POLICY SUMMARY
# ============================================================

def get_role_policy_summary(role):
    """
    Return a safe, serializable summary of a role's policy.
    """

    normalized_role = normalize_role(role)

    if normalized_role is None:
        return {
            "valid": False,
            "role": None,
            "permission_count": 0,
            "permissions": []
        }

    permissions = get_role_permissions(
        normalized_role
    )

    return {
        "valid": True,
        "role": normalized_role.value,
        "permission_count": len(permissions),
        "permissions": sorted(
            permission.value
            for permission in permissions
        ),
        "sensitive_permissions": sorted(
            permission.value
            for permission in permissions
            if is_sensitive_permission(permission)
        )
    }


# ============================================================
# POLICY REGISTRY VALIDATION
# ============================================================

def validate_role_policies():
    """
    Check that every defined role has a valid permission set.

    Returns a validation report.
    """

    errors = []

    for role in Role:

        if role not in ROLE_PERMISSIONS:
            errors.append(
                f"Missing permission policy for {role.value}"
            )
            continue

        permissions = ROLE_PERMISSIONS[role]

        if not isinstance(permissions, frozenset):
            errors.append(
                f"Permissions for {role.value} are not immutable."
            )
            continue

        for permission in permissions:

            if not isinstance(permission, Permission):
                errors.append(
                    f"Invalid permission in role {role.value}"
                )

    return {
        "valid": len(errors) == 0,
        "roles_checked": len(Role),
        "errors": errors
    }
