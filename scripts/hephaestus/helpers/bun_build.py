import subprocess, time
from ..utils import try_get_semantic_version

def get_tags(env):
    return { 'latest': 'latest', 'alpha': 'alpha' }

def get_pack_tag(env):
    version_from_env = env.get('BUN_PUBLISH_VERSION')
    if version_from_env:
        return version_from_env

    commit_tag = env.get('CI_COMMIT_TAG')
    if commit_tag is not None:
        version = try_get_semantic_version(commit_tag)
        if version is not None:
            return version

    result = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        version = try_get_semantic_version(result.stdout.strip())
        if version is None:
            version = "0.0.1"
    else:
        version = "0.0.1"

    if 'CI_COMMIT_BRANCH' in env:
        return version + '-alpha-' + env['CI_COMMIT_BRANCH'].replace('/', '-') + '-' + env['CI_COMMIT_SHORT_SHA']

    return version + '-alpha-' + str(int(time.time()))

def should_use_manual_push(task, tag_source, env):
    auto_push_on = task.get('auto')
    if auto_push_on is None:
        return True

    source = env['ROOT_PIPELINE_SOURCE']
    has_tag = 'CI_COMMIT_TAG' in env
    branch = env.get('CI_COMMIT_BRANCH')

    def check_entry(entry):
        nonlocal source
        nonlocal has_tag
        nonlocal branch
        if 'source' in entry:
            if entry['source'] != source:
                return False
        if 'has_tag' in entry:
            if bool(entry['has_tag']) != has_tag:
                return False
        if 'branch' in entry:
            if entry['branch'] != branch:
                return False
        if 'tag_source' in entry:
            if entry['tag_source'] != tag_source:
                return False
        return True

    for entry in auto_push_on:
        if check_entry(entry):
            return False
    return True

def get_job_discriminator(task):
    if 'name' in task:
        return f':{task["name"]}'
    return ''
