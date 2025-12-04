import frappe

def get_context(context):
    # LOG: Homepage rendering
    user = frappe.session.user
    frappe.logger().info(f"[INDEX PAGE] Rendering homepage for user: {user}")

    # ---------------------------
    # SLIDER (Homepage Carousel Slide)
    # ---------------------------
    slides = frappe.get_all(
        "Homepage Carousel Slide",
        filters={"published": 1},
        fields=[
            "title_line_1",
            "title_line_2",
            "title_line_3",
            "description",
            "media_type",
            "image",
            "youtube_embed",
            "`order`",
        ],
        order_by="`order` asc",
        ignore_permissions=True,   # ✅ so Guest/website users can see
    )

    # Optional: fallback slide if no published records
    if not slides:
        frappe.logger().warning("[INDEX PAGE] No carousel slides found, using fallback")
        slides = [{
            "title_line_1": "Welcome to Lyncspace",
            "title_line_2": "Build smart web apps",
            "title_line_3": "",
            "description": "Control all homepage content using Frappe Doctypes.",
            "media_type": "None",
            "image": "",
            "youtube_embed": "",
            "order": 1,
        }]
    else:
        frappe.logger().info(f"[INDEX PAGE] Loaded {len(slides)} carousel slides")

    context.slides = slides

    # ---------------------------
    # HERO TEXT (single doctype)
    # ---------------------------
    try:
        context.hero = frappe.get_single("Hero Section Text")
        frappe.logger().info("[INDEX PAGE] Loaded hero section text")
    except Exception as e:
        frappe.logger().warning(f"[INDEX PAGE] Hero section not found: {str(e)}")
        context.hero = None

    # ---------------------------
    # FEATURES
    # ---------------------------
    context.features = frappe.get_all(
        "Feature",
        filters={"published": 1},
        fields=["title", "icon", "description", "`order`"],
        order_by="`order` asc",
        ignore_permissions=True,
    )
    frappe.logger().info(f"[INDEX PAGE] Loaded {len(context.features)} features")

    # ---------------------------
    # TECHNOLOGY LOGOS
    # ---------------------------
    context.tech_logos = frappe.get_all(
        "Technology Logo",
        filters={"published": 1},
        fields=["tech_name", "logo", "`order`"],
        order_by="`order` asc",
        ignore_permissions=True,
    )
    frappe.logger().info(f"[INDEX PAGE] Loaded {len(context.tech_logos)} technology logos")

    # STATIC BANNER BACKGROUND
    context.banner_bg = "/assets/lyncspace_app/img/banner-bg.jpg"

    frappe.logger().info(f"[INDEX PAGE] ✓ Homepage context ready for user: {user}")
    return context
