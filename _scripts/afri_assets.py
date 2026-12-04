"""Structured discovery for the existing public AFRI research downloads."""

ASSETS = {
    'afri-series': (
        ('CreativeWork', 'afri-study-register.json', 'AFRI study register',
         'Versioned study identities, evidence status and proposed research; proposed studies have no results.',
         'application/json'),
        ('CreativeWork', 'ai-financial-analysis-benchmark-protocol.md',
         'Proposed AI financial analysis benchmark protocol',
         'Prospective protocol with a constructed calibration example; not preregistration for AFRI-001 or comparative model results.',
         'text/markdown'),
        ('CreativeWork', 'afri-citation-reproduction-guide.md', 'AFRI citation and reproduction guide',
         'Study citations, reference-arithmetic instructions and evidence limits; not a new study or independent response verification.',
         'text/markdown'),
    ),
    'afri-001-costco': (
        ('CreativeWork', 'afri-001-intended-prompts.md', 'AFRI-001 intended prompts',
         'Transcribed intended prompts, not evidence of identical delivered inputs.',
         'text/markdown'),
        ('Dataset', 'afri-001-costco-reference.json',
         'AFRI-001 reference inputs and provisional observations',
         'Financial inputs, reference answers and transcribed aggregate observations; no raw response exports or independently rescored results.',
         'application/json'),
        ('SoftwareSourceCode', 'afri-001-verify.py', 'AFRI-001 offline calculation checker',
         'Python reference arithmetic and recorded observation checks; no network, model calls or response grading.',
         'text/x-python'),
    ),
}


def parts(page_id, origin):
    """Return fresh nodes for files already linked on the relevant public page."""
    result = []
    for kind, filename, name, description, media_type in ASSETS[page_id]:
        url = origin + '/downloads/' + filename
        node = {'@type': kind, '@id': url, 'name': name,
                'description': description, 'url': url, 'encodingFormat': media_type}
        if kind == 'Dataset':
            del node['encodingFormat']
            node['distribution'] = {'@type': 'DataDownload', 'contentUrl': url,
                                    'encodingFormat': media_type}
            node['version'] = '0.1'
        if kind == 'SoftwareSourceCode':
            node['programmingLanguage'] = 'Python'
        result.append(node)
    return result
