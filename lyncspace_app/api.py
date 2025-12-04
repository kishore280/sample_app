import re
import difflib
import frappe
from frappe.utils import validate_email_address, escape_html
from werkzeug.exceptions import HTTPException

# SAFE REDIRECT CLASS
class SafeRedirect(HTTPException):
    code = 302
    def __init__(self, location):
        super().__init__()
        self.location = location

    def get_response(self, environ=None):
        from werkzeug.wrappers import Response
        resp = Response("", status=302)
        resp.headers["Location"] = self.location
        return resp
    
@frappe.whitelist(allow_guest=True)
def submit_contact(lead_name=None, email_id=None, phone=None, notes=None):
    # LOG: Contact form submission attempt
    frappe.logger().info(f"[CONTACT FORM] Submission attempt - Name: {lead_name}, Email: {email_id}")

    # ---------- Normalize ----------
    lead_name = (lead_name or "").strip()
    email_id = (email_id or "").strip()
    phone = (phone or "").strip()
    notes = (notes or "").strip()

    errors = {}

    # ---------- Name validation ----------
    if not lead_name:
        errors["lead_name"] = "Name is required."
    elif not re.fullmatch(r"[A-Za-z ]{2,50}", lead_name):
        errors["lead_name"] = "Name must contain only letters and spaces. Numbers are not allowed."

    # ---------- Email validation ----------
    if not email_id:
        errors["email_id"] = "Email is required."
    elif not validate_email_address(email_id, throw=False):
        errors["email_id"] = "Enter a valid email address."

    # ---------- Phone validation ----------
    if not phone:
        errors["phone"] = "Phone number is required."
    elif not re.fullmatch(r"\d{10}", phone):
        errors["phone"] = "Phone number must be exactly 10 digits."
    elif phone == "0000000000":
        errors["phone"] = "Please enter a valid phone number."

    # ---------- Notes validation ----------
    if not notes:
        errors["notes"] = "Message is required."
    elif len(notes.split()) < 10:
        errors["notes"] = "Message must be at least 10 words."

    # ---------- If validation failed, return cleanly ----------
    if errors:
        frappe.logger().warning(f"[CONTACT FORM] Validation failed - Errors: {errors}")
        return {
            "status": "validation_error",
            "errors": errors,
        }

    # ---------- Duplicate check (email or phone) ----------
    existing_lead = None
    if email_id:
        existing_lead = frappe.db.exists("Lead", {"email_id": email_id})
    if not existing_lead and phone:
        existing_lead = frappe.db.exists("Lead", {"phone": phone})

    if existing_lead:
        frappe.logger().info(f"[CONTACT FORM] Duplicate lead found - Lead ID: {existing_lead}")
        return {"status": "exists", "lead_id": existing_lead}

    # ---------- Create Lead + optional CRM Note ----------
    try:
        lead = frappe.get_doc({
            "doctype": "Lead",
            "lead_name": lead_name,
            "email_id": email_id,
            "phone": phone,
        })
        lead.insert(ignore_permissions=True)

        if notes:
            safe_notes = escape_html(notes)
            crm_note = frappe.get_doc({
                "doctype": "CRM Note",
                "parent": lead.name,
                "parenttype": "Lead",
                "parentfield": "notes",
                "note": f"<div class='ql-editor read-mode'><p>{safe_notes}</p></div>",
                "added_by": "Guest",
            })
            crm_note.insert(ignore_permissions=True)

        frappe.db.commit()
        frappe.logger().info(f"[CONTACT FORM] ✓ Success - Lead created: {lead.name}, Email: {email_id}")
        return {"status": "success", "lead_id": lead.name}

    except Exception as e:
        # Log the real traceback for you in the logs, but return clean JSON to the client
        frappe.log_error(frappe.get_traceback(), "Contact Form submit_contact failed")
        frappe.logger().error(f"[CONTACT FORM] ✗ Error creating lead - Email: {email_id}, Error: {str(e)}")
        return {
            "status": "error",
            "message": "Internal error while saving your details. Please try again later.",
        }



# BLOCK PUBLIC ACCESS TO /app (Desk)


# def block_desk_access():
#     request = frappe.local.request
#     path = (request.path or "")

#     # allowed for all
#     if path.startswith("/api") or path.startswith("/assets") or path.startswith("/files"):
#         return

#     # Desk login/logout to be blocked for guest
#     DESK_PROTECTED = [
#         "/app/login",
#         "/app/logout",
#     ]

#     # Block desk login pages
#     if path in DESK_PROTECTED and frappe.session.user == "Guest":
#         raise SafeRedirect("/")

#     # Block desk area entirely for guest
#     if path.startswith("/app") and frappe.session.user == "Guest":
#         raise SafeRedirect("/")



# AUTO-CORRECT ROUTES

# ---------------------------------------------------------
# 2) AUTO-CORRECT WRONG URLS (FUZZY MATCHING)
# ---------------------------------
VALID_ROUTES = [
    "/", "/home", "/index",
    "/about", "/services", "/careers", "/contact"
]

def autocorrect_routes():
    request = frappe.local.request
    path = (request.path or "").lower()

    if path == "/home":
        frappe.logger().info(f"[AUTOCORRECT] Redirecting /home → /index")
        raise SafeRedirect("/index")

    # Ignore internal paths
    if (
        path.startswith("/app")
        or path.startswith("/api")
        or path.startswith("/assets")
        or path.startswith("/files")
    ):
        return

    # Valid route
    if path in VALID_ROUTES:
        return

    # fuzzy match
    match = difflib.get_close_matches(path, VALID_ROUTES, n=1, cutoff=0.6)
    if match:
        frappe.logger().info(f"[AUTOCORRECT] Fuzzy match redirect: {path} → {match[0]}")
        raise SafeRedirect(match[0])
    else:
        # Log invalid route that couldn't be corrected
        if path and not path.startswith(("/app", "/api", "/assets", "/files")):
            frappe.logger().warning(f"[AUTOCORRECT] Invalid route with no fuzzy match: {path}")


# ALLOWED LOGIN ROLES
# -----------------------------------------

# System Role allowed full access:
SYSTEM_ALLOWED = ["Administrator"]

# Website User allowed login (but NOT desk):
WEB_LOGIN_ALLOWED = ["Member"]


# -----------------------------------------
# BLOCK LOGIN + DESK ACCESS
# -----------------------------------------
def block_desk_access():
    req = frappe.local.request
    path = (req.path or "")
    user = frappe.session.user

    # LOG: Every request (can be noisy, but useful for debugging)
    frappe.logger().debug(f"[ACCESS CONTROL] Path: {path}, User: {user}")

    # -----------------------------------------
    # ALWAYS ALLOW SYSTEM ASSETS / API
    # -----------------------------------------
    if path.startswith(("/assets", "/api", "/files")):
        return

    # -----------------------------------------
    # GUEST RESTRICTIONS
    # -----------------------------------------
    if user == "Guest":
        frappe.logger().info(f"[ACCESS CONTROL] Guest accessing: {path}")

        # Guest visiting /login → block
        if path == "/login":
            frappe.logger().info(f"[ACCESS CONTROL] ✗ Blocking Guest from /login → redirect to /")
            raise SafeRedirect("/")
        if path =="/logout":
            frappe.logger().info(f"[ACCESS CONTROL] ✗ Blocking Guest from /logout → redirect to /")
            raise SafeRedirect("/")
        # Guest visiting /app → block
        if path.startswith("/app"):
            frappe.logger().info(f"[ACCESS CONTROL] ✗ Blocking Guest from /app → redirect to /")
            raise SafeRedirect("/")

        frappe.logger().debug(f"[ACCESS CONTROL] ✓ Guest allowed to access public page: {path}")
        return  # Guest visiting public pages → allowed

    # -----------------------------------------
    # LOGGED-IN USER LOGIC
    # -----------------------------------------
    user_type = frappe.db.get_value("User", user, "user_type")
    roles = frappe.get_roles(user)

    frappe.logger().info(f"[ACCESS CONTROL] Logged-in user: {user}, Type: {user_type}, Roles: {roles}, Path: {path}")

    # -----------------------------------------
    # 1) ADMINISTRATOR → ALLOWED EVERYTHING
    # -----------------------------------------
    if user in SYSTEM_ALLOWED:
        frappe.logger().info(f"[ACCESS CONTROL] ✓ Administrator '{user}' allowed full access to: {path}")
        return

    # -----------------------------------------
    # 2) WEBSITE USER ACCESS LOGIC
    # -----------------------------------------
    if user_type == "Website User":

        # Member → can login, but NOT enter desk
        if "Member" in roles:
            if path.startswith("/app"):
                frappe.logger().info(f"[ACCESS CONTROL] ✗ Member '{user}' blocked from desk → redirect to /")
                raise SafeRedirect("/")
            frappe.logger().info(f"[ACCESS CONTROL] ✓ Member '{user}' allowed to access: {path}")
            return

        # Customer or others → logout + block
        frappe.logger().warning(f"[ACCESS CONTROL] ✗ Website User '{user}' (not Member) → force redirect to /")
        frappe.local.response = {"type": "redirect", "location": "/"}
        return

    # -----------------------------------------
    # 3) SYSTEM USER BUT NOT ADMIN
    # Allowed login + desk (normal employees)
    # -----------------------------------------
    if user_type == "System User":
        frappe.logger().info(f"[ACCESS CONTROL] ✓ System User '{user}' allowed access to: {path}")
        return
