import frappe

def get_context(context):
    # LOG: About page rendering
    user = frappe.session.user
    frappe.logger().info(f"[ABOUT PAGE] Rendering about page for user: {user}")

    # So changes reflect immediately
    context.no_cache = 1

    # TECHNOLOGY SKILLS (progress bars)
    context.skills = frappe.get_all(
        "Technology Skill",
        filters={"published": 1},
        fields=["tech_name", "percentage", "sort_order"],
        order_by="sort_order asc",
        ignore_permissions=True,  # 🔥 important for public website
    )
    frappe.logger().info(f"[ABOUT PAGE] Loaded {len(context.skills)} technology skills")

    # TECHNOLOGY LOGOS (logo slider)
    context.tech_logos = frappe.get_all(
        "Technology Logo",
        filters={"published": 1},
        fields=["tech_name", "logo", "`order`"],
        order_by="`order` asc",
        ignore_permissions=True,  # 🔥 same here
    )
    frappe.logger().info(f"[ABOUT PAGE] Loaded {len(context.tech_logos)} technology logos")

    frappe.logger().info(f"[ABOUT PAGE] ✓ About context ready for user: {user}")
    return context
