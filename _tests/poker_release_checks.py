"""Keep historical release evidence separate from today's course page checks."""
from hashlib import sha256
from urllib.parse import urlsplit

import html5lib
from release_snapshot import ROOT, git_archive_files, published_snapshot


def check_release(case, commit, history, baseline):
    pages, outputs = published_snapshot(commit)
    case.assertEqual(history.pages(pages), baseline['pages'])
    restored = history.outputs(outputs)
    case.assertEqual(set(map(str, restored)), set(baseline['outputs']))
    for path, text in restored.items():
        case.assertEqual(sha256(text.encode()).hexdigest(), baseline['outputs'][str(path)], path)

    # The older history.files() helper reads today's working tree. Check the
    # entire archived inventory instead, including hashes of the additions.
    additions = history.change()['new_files']
    sources = git_archive_files(commit, ('_source', '_scripts', 'assets', 'downloads'))
    case.assertEqual(set(sources), set(baseline['files']) | set(additions))
    for path, digest in additions.items():
        case.assertEqual(sha256(sources[path]).hexdigest(), digest, path)
    sources.update(git_archive_files(commit, baseline['extras']))
    for path, digest in {**baseline['files'], **baseline['extras']}.items():
        case.assertEqual(sha256(history.before(path, sources[path])).hexdigest(), digest, path)
        if path.endswith('.js'):
            case.assertEqual(sha256(sources[path]).hexdigest(), digest, path)


def page_scripts(source):
    doc = html5lib.parse(source, namespaceHTMLElements=False)
    return [(dict(tag.attrib), tag.text) for tag in doc.iter('script')
            if tag.get('type') != 'application/ld+json']


def check_current_scripts(case, commit, outputs, paths):
    """Compare executable tags and the actual local scripts used on these pages."""
    _, published = published_snapshot(commit)
    local = set()
    for path in paths:
        scripts = page_scripts(outputs[path])
        case.assertEqual(scripts, page_scripts(published[path]), path)
        for attrs, _ in scripts:
            src = urlsplit(attrs.get('src', ''))
            if not src.netloc and src.path:
                local.add(src.path.lstrip('/'))
    case.assertIn('assets/page-sharing.js', local)
    scripts = git_archive_files(commit, local)
    case.assertEqual(set(scripts), local)
    for path, raw in scripts.items():
        case.assertEqual((ROOT / path).read_bytes(), raw, path)
