import argparse
import re
from datetime import date
from html import escape
from pathlib import Path
from shutil import copytree

from case_studies import PROJECTS
from content import DATA
from icons import icon


ROOT = Path(__file__).parent
DIST = ROOT / "dist"
HOME = {"pl": "/", "en": "/en/"}
PROJECT_BASE = {"pl": "/realizacje/", "en": "/en/projects/"}
SECTIONS = ("about", "services", "process", "projects", "contact")
IMAGE_HEIGHTS = {
    "tower": 1152,
    "services": 1920,
    "process": 1920,
    "northgate": 1024,
    "riverside": 864,
    "atlas": 864,
    "stonebridge": 864,
    "team": 1152,
    "northgate-detail": 1152,
    "riverside-detail": 1152,
    "atlas-detail": 1152,
    "stonebridge-detail": 1152,
}


def project_url(language, project):
    return f"{PROJECT_BASE[language]}{project['slug']}/"


def photo(name, alt, *, base_path="", priority=False, widths=(768, 1280, 1536), sizes="(max-width: 760px) 100vw, 50vw"):
    root = f"{base_path}/assets/images/{name}"
    srcset = ", ".join(f"{root}-{width}.webp {width}w" for width in widths)
    width = widths[-1]
    height = round(IMAGE_HEIGHTS[name] * width / 1536)
    loading = 'fetchpriority="high"' if priority else 'loading="lazy" decoding="async"'
    return (
        f'<img src="{root}-{widths[-2]}.webp" srcset="{srcset}" sizes="{sizes}" '
        f'alt="{escape(alt)}" width="{width}" height="{height}" {loading}>'
    )


def brand(language, base_path=""):
    return f'''<a class="brand" href="{base_path}{HOME[language]}">
      <span class="brand-mark" aria-hidden="true"></span><span>NORDWERK</span>
    </a>'''


def section_links(language, base_path=""):
    return "".join(
        f'<a href="{base_path}{HOME[language]}#{section}">{escape(label)}</a>'
        for section, label in zip(SECTIONS, DATA[language]["nav"], strict=True)
    )


def header(language, alternate, base_path=""):
    t = DATA[language]
    alternate = f"{base_path}{alternate}"
    first = (
        f'<span lang="pl" aria-current="true">PL</span>' if language == "pl"
        else f'<a href="{alternate}" lang="pl" hreflang="pl">PL</a>'
    )
    second = (
        f'<span lang="en" aria-current="true">EN</span>' if language == "en"
        else f'<a href="{alternate}" lang="en" hreflang="en">EN</a>'
    )
    return f'''<a class="skip-link" href="#main-content">{escape(t["skip"])}</a>
    <header class="site-header" data-header>
      <div class="container header-inner">
        {brand(language, base_path)}
        <button class="menu-toggle" type="button" aria-expanded="false"
          aria-controls="site-navigation" data-menu-toggle>
          <span class="visually-hidden">{escape(t["menu"])}</span><span class="menu-icon" aria-hidden="true"></span>
        </button>
        <div class="header-menu" id="site-navigation" data-menu>
          <nav class="site-nav" aria-label="{escape(t['nav_label'])}">{section_links(language, base_path)}</nav>
          <div class="header-actions">
            <div class="language-switch" role="group" aria-label="{escape(t['language_label'])}">
              {first}<span class="language-divider" aria-hidden="true"></span>{second}
            </div>
            <a class="button button--primary header-quote" href="{base_path}{HOME[language]}#contact">{escape(t["quote"])}</a>
          </div>
        </div>
      </div>
    </header>'''


def contact_details(language, *, class_name, show_labels=True):
    icons = ("mail", "phone", "map-pin")
    label_class = "" if show_labels else ' class="visually-hidden"'
    details = "".join(
        f'<div><dt>{icon(symbol)}<span{label_class}>{escape(label)}</span></dt><dd>{escape(value)}</dd></div>'
        for symbol, (label, value) in zip(icons, DATA[language]["contact_details"], strict=True)
    )
    return f'<dl class="{class_name}">{details}</dl>'


def footer(language, base_path=""):
    t = DATA[language]
    if language == "pl":
        nav_label, map_label, share_label, copy_label = "Nawigacja stopki", "Mapa Polski", "Nasze media", "Kopiuj link"
        map_action = "Otwórz mapę"
        nav_heading = "Na stronie"
        linkedin_label, facebook_label = "Udostępnij na LinkedIn", "Udostępnij na Facebooku"
        copied, copy_failed = "Skopiowano link.", "Link do skopiowania"
        local = "Do udostępnienia w mediach potrzebny jest publiczny adres. Możesz skopiować link lokalny."
    else:
        nav_label, map_label, share_label, copy_label = "Footer navigation", "Map of Poland", "Our social channels", "Copy link"
        map_action = "Open map"
        nav_heading = "On this site"
        linkedin_label, facebook_label = "Share on LinkedIn", "Share on Facebook"
        copied, copy_failed = "Link copied.", "Link to copy"
        local = "Social sharing needs a public address. You can copy the local link."
    contacts = contact_details(language, class_name="footer-details", show_labels=False)
    return f'''<footer class="site-footer">
      <div class="container">
        <div class="footer-layout">
          <div class="footer-content" data-reveal>
            <div class="footer-identity">
              <div class="footer-brand">{brand(language, base_path)}<p>{escape(t["footer_description"])}</p></div>
              <div class="footer-share" role="group" aria-labelledby="share-label" data-footer-share hidden>
                <p class="footer-group-title" id="share-label">{share_label}</p>
                <div class="footer-share-actions">
                  <button class="footer-action footer-action--icon" type="button" data-share-network="linkedin"
                    aria-label="{linkedin_label}" title="{linkedin_label}">{icon("linkedin")}</button>
                  <button class="footer-action footer-action--icon" type="button" data-share-network="facebook"
                    aria-label="{facebook_label}" title="{facebook_label}">{icon("facebook")}</button>
                  <button class="footer-action footer-action--icon" type="button" data-copy-link
                    aria-label="{copy_label}" title="{copy_label}">{icon("link")}</button>
                </div>
                <p class="footer-share-status" role="status" data-share-status data-copied="{copied}"
                  data-copy-failed="{copy_failed}" data-local="{local}"></p>
              </div>
            </div>
            <div class="footer-directory">
              <div>
                <p class="footer-group-title">{nav_heading}</p>
                <nav class="footer-links" aria-label="{nav_label}">{section_links(language, base_path)}</nav>
              </div>
              <div>
                <p class="footer-group-title">{escape(t["contact_details_heading"])}</p>
                {contacts}
              </div>
            </div>
          </div>
          <div class="footer-map" id="footer-map">
            <a class="footer-map-link footer-action footer-action--icon" href="https://www.openstreetmap.org/#map=6/52.13/19.4"
              target="_blank" rel="noopener noreferrer" aria-label="{map_action}" title="{map_action}">{icon("arrow-up-right")}</a>
            <iframe class="footer-map-preview" title="{map_label}" loading="lazy"
              referrerpolicy="no-referrer"
              src="https://www.openstreetmap.org/export/embed.html?bbox=13.7%2C48.4%2C24.6%2C55.4&amp;layer=mapnik"></iframe>
          </div>
        </div>
        <div class="footer-bottom">
          <span>© {date.today().year} NORDWERK</span><span>{escape(t["footer_note"])}</span>
        </div>
      </div>
    </footer>'''


def page(language, alternate, kind, title, description, main, *, base_path=""):
    theme_color = "#eff1ec" if kind == "home" else "#162b37"
    assets = f"{base_path}/assets"
    return f'''<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="{theme_color}">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="icon" href="{assets}/mark.svg" type="image/svg+xml">
  <link rel="preload" href="{assets}/fonts/manrope-variable.woff" as="font" type="font/woff" crossorigin>
  <script>document.documentElement.classList.add("has-js");</script>
  <link rel="stylesheet" href="{assets}/site.css">
  <link rel="stylesheet" href="{assets}/detail.css">
  <script src="{assets}/site.js" defer></script>
</head>
<body data-page="{kind}">
  {header(language, alternate, base_path)}
  <main id="main-content" tabindex="-1">{main}</main>
  {footer(language, base_path)}
</body>
</html>'''


def form_field(language, name):
    t = DATA[language]
    label, hint, message = map(escape, t["fields"][name])
    required = name in {"name", "email", "projectType", "message"}
    error_id = f"{name}-error"
    attributes = f'id="{name}" name="{name}" aria-describedby="{error_id}"'
    if required:
        attributes += " required"
    hint_attribute = f' placeholder="{hint}"' if hint else ""

    if name == "projectType":
        options = "".join(f'<option>{escape(project[language]["type"])}</option>' for project in PROJECTS)
        other = "Inny typ inwestycji" if language == "pl" else "Other project type"
        control = (
            f'<select {attributes}><option value="" disabled selected>{escape(t["project_placeholder"])}</option>'
            f'{options}<option>{other}</option></select>'
        )
    elif name == "message":
        control = f'<textarea {attributes}{hint_attribute} rows="4" maxlength="1600"></textarea>'
    else:
        input_type = {"email": "email", "phone": "tel"}.get(name, "text")
        autocomplete = {"name": "name", "company": "organization", "phone": "tel", "email": "email"}[name]
        spelling = ' spellcheck="false"' if input_type == "email" else ""
        control = (
            f'<input {attributes}{hint_attribute} type="{input_type}" '
            f'autocomplete="{autocomplete}" maxlength="160"{spelling}>'
        )

    wide = " form-field--wide" if name in {"projectType", "message"} else ""
    indicator = ' <span aria-hidden="true">*</span>' if required else ""
    return f'''<div class="form-field{wide}" data-form-field>
      <label for="{name}">{label}{indicator}</label>
      {control}
      <p class="field-error" id="{error_id}" data-field-error data-message="{message}"></p>
    </div>'''


def contact(language):
    t = DATA[language]
    fields = "".join(form_field(language, name) for name in ("name", "company", "email", "phone", "projectType", "message"))
    contacts = contact_details(language, class_name="contact-details")
    no_script = (
        "Ten formularz wymaga włączonego JavaScript." if language == "pl"
        else "Enable JavaScript to try this form."
    )
    return f'''<section class="contact" id="contact">
      <div class="container">
        <div class="contact-heading">
          <h2 class="section-title">{escape(t["contact_heading"])}</h2>
          <p class="contact-intro">{escape(t["contact_description"])}</p>
        </div>
        <div class="contact-layout" data-reveal>
          <div class="form-panel">
          <form class="quote-form" method="post" data-quote-form>
            <div class="form-header">
              <h3>{escape(t["form_heading"])}</h3>
              <p class="form-required">{escape(t["form_required_note"])}</p>
            </div>
            <noscript><p>{no_script}</p></noscript>
            <fieldset data-form-controls disabled>
              <legend class="visually-hidden">{escape(t["quote"])}</legend>
              <div class="form-grid">{fields}</div>
              <div class="form-actions">
                <button class="button button--primary" type="submit">
                  <span>{escape(t["submit"])}</span>{icon("arrow-up-right")}
                </button>
              </div>
            </fieldset>
            <p class="form-status" role="status" data-form-status data-message="{escape(t["success"])}"></p>
          </form>
          </div>
          <aside class="contact-info" aria-labelledby="contact-info-heading">
            <h3 class="contact-info-title" id="contact-info-heading">{escape(t["contact_details_heading"])}</h3>
            {contacts}
          </aside>
        </div>
      </div>
    </section>'''


def home_page(language, base_path=""):
    t = DATA[language]
    other = "en" if language == "pl" else "pl"
    hero_title = escape(t["hero_heading"])
    hero_image = photo("tower", t["hero_alt"], base_path=base_path, priority=True, widths=(768, 1120, 1448), sizes="100vw")
    services_image = photo("services", t["services_image_alt"], base_path=base_path, widths=(768, 1120), sizes="(max-width: 760px) 90vw, 39vw")
    process_image = photo("process", t["process_image_alt"], base_path=base_path, widths=(768, 1120), sizes="(max-width: 760px) 90vw, 43vw")
    services = "".join(
        f'<li><h3>{escape(title)}</h3><p>{escape(description)}</p></li>'
        for title, description in t["services"]
    )
    process_icons = ("conversation", "plan", "build", "checklist")
    process = []
    for index, (symbol, (title, description), output) in enumerate(
        zip(process_icons, t["process"], t["process_outputs"], strict=True)
    ):
        initial = " open" if index == 0 else ""
        process.append(f'''<details class="process-stage" name="process-stage"{initial}>
          <summary><span class="process-icon">{icon(symbol)}</span>
            <span>{escape(title)}</span><span class="process-toggle" aria-hidden="true"></span>
          </summary>
          <div class="process-stage-copy"><p>{escape(description)}</p><p class="process-output">{escape(output)}</p></div>
        </details>''')
    lead_project, *more_projects = PROJECTS
    project_index = "".join(project_index_item(language, project, base_path) for project in more_projects)
    advantages = "".join(f'<li>{escape(value)}</li>' for value in t["why"])
    team_image = photo("team", t["team_alt"], base_path=base_path)
    main = f'''
    <section class="hero">
      <div class="container hero-inner">
        <h1>{hero_title}</h1>
        <p>{escape(t["hero_description"])}</p>
        <div class="hero-actions">
          <a class="button button--primary" href="#contact">{escape(t["quote"])}</a>
          <a class="hero-projects-link" href="#projects">{escape(t["view_projects"])}</a>
        </div>
      </div>
      <div class="hero-media">{hero_image}</div>
    </section>
    <section class="about" id="about">
      <div class="container about-layout" data-reveal>
        <h2 class="section-title">{escape(t["about_heading"])}</h2>
        <p class="section-description">{escape(t["about_description"])}</p>
      </div>
    </section>
    <section class="services" id="services">
      <div class="container">
        <h2 class="section-title services-heading">{escape(t["services_heading"])}</h2>
        <div class="services-body" data-reveal>
          <ul class="service-list" role="list">{services}</ul>
          <div class="services-image">{services_image}</div>
        </div>
      </div>
    </section>
    <section class="process" id="process">
      <div class="container process-layout">
        <div class="process-content">
          <h2 class="section-title">{escape(t["process_heading"])}</h2>
          <p class="process-intro">{escape(t["process_intro"])}</p>
          <div class="process-stages">{"".join(process)}</div>
        </div>
        <div class="process-media">{process_image}</div>
      </div>
    </section>
    <section class="projects" id="projects">
      <div class="container">
        <div class="projects-intro">
          <h2 class="section-title">{escape(t["projects_heading"])}</h2>
          <p class="section-description">{escape(t["projects_description"])}</p>
        </div>
        <div class="portfolio-layout" data-reveal>
          {featured_project(language, lead_project, base_path)}
          <ul class="project-index">{project_index}</ul>
        </div>
      </div>
    </section>
    <section class="team">
      <div class="container team-layout" data-reveal>
        <div class="team-copy">
          <h2 class="section-title">{escape(t["team_heading"])}</h2>
          <p class="section-description">{escape(t["team_description"])}</p>
          <h3>{escape(t["why_heading"])}</h3>
          <ul class="team-details">{advantages}</ul>
        </div>
        <div class="team-picture">{team_image}</div>
      </div>
    </section>
    {contact(language)}'''
    return page(language, HOME[other], "home", t["meta_title"], t["meta_description"], main, base_path=base_path)


def featured_project(language, project, base_path=""):
    details = project[language]
    title = escape(project["title"])
    picture = photo(project["image"], details["alt"], base_path=base_path, sizes="(max-width: 760px) 90vw, 54vw")
    return f'''<article class="project-feature">
      <a class="project-feature-link" href="{base_path}{project_url(language, project)}" aria-labelledby="featured-project-title">
        <div class="project-feature-image">{picture}</div>
        <p class="project-type">{escape(details["type"])}</p>
        <h3 id="featured-project-title">{title}</h3>
      </a>
      <p class="project-summary">{escape(details["summary"])}</p>
    </article>'''


def project_index_item(language, project, base_path=""):
    details = project[language]
    picture = photo(project["image"], "", base_path=base_path, widths=(320, 768), sizes="(max-width: 480px) 27vw, 9rem")
    return f'''<li><a href="{base_path}{project_url(language, project)}">
      <span class="project-index-image">{picture}</span>
      <span class="project-index-copy">
        <span class="project-type">{escape(details["type"])}</span>
        <span class="project-index-title">{escape(project["title"])}</span>
        <span class="project-index-summary">{escape(details["summary"])}</span>
      </span>
    </a></li>'''


def case_page(language, project, next_project, base_path=""):
    t = DATA[language]
    details = project[language]
    other = "en" if language == "pl" else "pl"
    title = escape(project["title"])
    picture = photo(project["image"], details["alt"], base_path=base_path, priority=True, sizes="100vw")
    detail_photo = photo(
        f"{project['image']}-detail", details["detail_alt"], widths=(768, 1120, 1448),
        base_path=base_path, sizes="(max-width: 760px) 90vw, 48vw",
    )
    overview = "".join(f'<p>{escape(paragraph)}</p>' for paragraph in details["overview"])
    scope = "".join(f'<li>{escape(item)}</li>' for item in details["scope"])
    approach = "".join(
        f'<div><dt>{escape(heading)}</dt><dd>{escape(description)}</dd></div>'
        for heading, description in details["approach"]
    )
    main = f'''
    <section class="case-hero">
      <div class="case-hero-media">{picture}</div>
      <div class="container case-hero-content">
        <a class="case-back" href="{base_path}{HOME[language]}#projects" aria-label="{escape(t["back_projects"])}"
          title="{escape(t["back_projects"])}">{icon("arrow-left")}</a>
        <div class="case-hero-copy">
          <p class="section-label">{escape(details["type"])}</p>
          <h1>{title}</h1>
          <p class="case-hero-summary">{escape(details["summary"])}</p>
        </div>
      </div>
    </section>
    <section class="case-detail">
      <div class="container case-detail-grid" data-reveal>
        <div><h2 class="case-section-title">{escape(t["project_overview_label"])}</h2>{overview}</div>
        <div><h2 class="case-section-title">{escape(t["project_scope_label"])}</h2><ul class="case-scope">{scope}</ul></div>
      </div>
    </section>
    <section class="case-approach">
      <div class="container case-approach-layout" data-reveal>
        <div class="case-approach-copy">
          <h2 class="case-section-title">{escape(details["approach_heading"])}</h2>
          <dl class="case-decisions">{approach}</dl>
        </div>
        <div class="case-figure">{detail_photo}</div>
      </div>
    </section>
    <section class="case-actions">
      <div class="container case-actions-layout">
        <div class="case-inquiry">
          <h2 class="case-section-title">{escape(t["case_cta_heading"])}</h2>
          <p>{escape(t["case_cta_description"])}</p>
          <a class="button button--primary" href="{base_path}{HOME[language]}#contact">{escape(t["case_cta_label"])}</a>
        </div>
        <div class="case-next">
          <p>{escape(t["next_project"])}</p>
          <a href="{base_path}{project_url(language, next_project)}">{escape(next_project["title"])}</a>
        </div>
      </div>
    </section>'''
    return page(
        language, project_url(other, project), "case", f'{project["title"]} | NORDWERK',
        details["summary"], main, base_path=base_path,
    )


def write_page(url, html):
    folder = DIST / url.strip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(html, encoding="utf-8")


def build(base_path=""):
    copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True)
    for language in DATA:
        write_page(HOME[language], home_page(language, base_path))
        for i, project in enumerate(PROJECTS):
            next_project = PROJECTS[(i + 1) % len(PROJECTS)]
            write_page(project_url(language, project), case_page(language, project, next_project, base_path))


def normalize_base_path(value):
    path = value.strip("/")
    if not path:
        return ""
    if (
        value.startswith("//")
        or not re.fullmatch(r"[A-Za-z0-9._~-]+(?:/[A-Za-z0-9._~-]+)*", path)
        or any(part in {".", ".."} for part in path.split("/"))
    ):
        raise argparse.ArgumentTypeError("expected a URL path such as /NORDWERK_p")
    return f"/{path}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate the NORDWERK static site.")
    parser.add_argument("--base-path", default="", type=normalize_base_path, help="URL path where the site is served")
    build(parser.parse_args().base_path)
    print("NORDWERK: 10 pages generated in dist/")
