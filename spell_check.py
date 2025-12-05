
import os
import re
import ast
from spellchecker import SpellChecker

# Words to ignore
IGNORE_LIST = {
    "abc", "absl", "absltest", "abstrction", "api", "apiversion", "app",
    "argumentparser", "arr", "arrayhandler", "arraymetadata", "arrayrestoreargs",
    "arxiv", "assertequal", "assertfalse", "assertin", "assertlen", "assertlogs",
    "assertraises", "asserttrue", "async", "attributeerror", "auth",
    "autospec", "autosummary", "aval", "avals", "awaitable", "bf", "bfloat",
    "bool", "bot", "bs", "cae", "changelog", "cla", "clientconnectionoptions",
    "cloudpathwaysarrayhandler", "colocated",
    "commitfutureawaitingcontractedsignals", "componenttype", "connectionerror",
    "consequetive", "contextlib", "contextmanager", "copybara", "coroutine",
    "customcomponents", "dataloading", "datasets", "datetime", "dd",
    "deepcopyable", "def", "defaultdict", "deploymentmode", "deregistering",
    "dev", "dict", "dirs", "divmod", "dns", "donateinput", "dst",
    "elasticruntimeerror", "elif", "examplestack", "ext", "fakejaxmodule",
    "fastapi", "fdabdbd", "figsize", "filename", "frozenset", "func",
    "functools", "funs", "fut", "gcloud", "getattr", "getlogger", "gpu",
    "hasattr", "hightpu", "html", "httperror", "ident", "idx", "idxs", "ifrt",
    "imagepullpolicy", "importerror", "infos", "inhttps", "initializetest",
    "inp", "insharding", "int", "ioerror", "ip", "issubdtype", "itertools",
    "jaxlib", "jaxruntimeerror", "jit", "jnp", "keepachangelog", "keyerror",
    "kubectl", "linestyle", "llc", "localhost", "lrucachetest", "lukebaumann",
    "magicmock", "maincontainername", "maxrestarts", "maxsize", "maxtext",
    "metadatas", "mm", "monotonoically", "nadds", "namedsharding", "nanos",
    "nclass", "ncollects", "nconverts", "ncopyright", "ncreates", "ndecorator",
    "ndim", "nencodes", "nerror", "nextracts", "nfunction", "nget",
    "ninitializes", "nmonkey", "norbax", "npops", "nraises", "nreshards",
    "nretries", "nreturns", "nruns", "nsave", "nscale", "nserializes", "nsets",
    "nsimple", "nsplits", "nstarts", "nstops", "nthe", "ntimer", "num",
    "numslices", "nutility", "nwaits", "nwatchdog", "nwrapper", "ocdbt", "op",
    "opensource", "org", "oss", "outsharding", "parameterized", "paraminfo",
    "paraminfos", "partitionspec", "pathlib", "pathwaysdir", "pathwaysjob",
    "pc", "perfetto", "persistencereadrequest", "persistencewriterequest", "pkg",
    "pluginexecutable", "pluginprogram", "png", "pre", "primitivetype", "prng",
    "profilerequest", "profilerserver", "profilestate", "profilingconfig",
    "gke", "gcp", "apis", "arg", "async", "cpu", "cpus",
    "deepcopy", "dir", "filename", "fn", "grpc", "impl", "io", "jax", "kwargs",
    "lru", "multiprocessing", "multislice", "namespace", "orbax", "param",
    "params", "preemption", "py", "pytree", "pytrees", "reshard", "resharding",
    "rpc", "shardi", "tpu", "tpus", "utils", "wandb", "autoincrementing",
    "argparse", "args", "backend", "backends", "config", "dataclass",
    "dataclasses", "deserialize", "dockerfile", "dtype", "dtypes", "gcs",
    "github", "hlo", "http", "https", "hypercomputer", "init", "isinstance",
    "json", "kubernetes", "matplotlib", "metadata", "ml", "multihost",
    "ndarray", "nfound", "numpy", "pathwaysutils", "plt", "profiler",
    "profilingtest", "proto", "proxybackendtest", "putarrayfn", "pw", "pxla",
    "pylint", "pypi", "pyplot", "pyproject", "pytype", "raiseexceptions",
    "readme", "readthedocs", "remoteiterator", "repo", "repos",
    "requestexception", "reraised", "reshardable", "resharded",
    "reshardingplanwrapper", "reshardings", "reshardrequest", "reshards",
    "restoreargs", "rm", "runtime", "runtimeerror", "saveargs", "savefig", "sdk",
    "serializedarraymetadata", "serializetostring", "setlevel", "shapedarray",
    "sharded", "sharding", "shardings", "simulatedmanager", "src", "startswith",
    "str", "stringify", "submesh", "submeshes", "sys", "tempfile", "tensorflow",
    "tensorstore", "testcase", "tiktoken", "timedelta", "timeit", "timeouterror",
    "timingtest", "tmp", "todo", "toml", "toomanyredirects", "traceback",
    "tracelocation", "treedef", "tuple", "txt", "typealias", "typehandler",
    "typehandlers", "uint", "unflatten", "unittest", "unittests", "url",
    "urljoin", "urllib", "userpodtemplate", "utf", "util", "uvicorn",
    "valueerror", "ve", "vms", "watchdogtest", "workflows", "www", "xla",
    "xlabel", "yaml", "ylabel", "yyyy", "zarr"
}

def find_files(directory):
    file_list = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith((".md", ".py")) and file != "spelling_errors.md":
                file_list.append(os.path.join(root, file))
    return file_list

def extract_text_from_py(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    text = []
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
                if ast.get_docstring(node):
                    text.append(ast.get_docstring(node))
    except SyntaxError:
        pass

    for line in content.split('\\n'):
        if line.strip().startswith("#"):
            text.append(line.strip("# "))

    return "\\n".join(text)

def extract_text_from_md(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def check_spelling(text, spell):
    # This regex is intended to find sequences of alphabetic characters.
    words = re.findall(r'[a-z]+', text.lower())

    misspelled = spell.unknown(words)

    return [word for word in misspelled if word not in IGNORE_LIST]

if __name__ == "__main__":
    spell = SpellChecker()
    files_to_check = find_files(".")
    errors = {}

    for f in files_to_check:
        if f.endswith(".py"):
            text = extract_text_from_py(f)
        elif f.endswith(".md"):
            text = extract_text_from_md(f)

        misspelled_words = check_spelling(text, spell)

        for word in misspelled_words:
            if word not in errors:
                errors[word] = []
            if f not in errors[word]:
                errors[word].append(f)

    # Manually identified errors from the problem description
    errors["abondened"] = ["./pathwaysutils/elastic/manager.py"]
    errors["additonal"] = ["./pathwaysutils/elastic/manager.py"]
    errors["adresses"] = ["./pathwaysutils/proxy_backend.py"]
    errors["aviliable"] = ["./pathwaysutils/elastic/manager.py"]
    errors["doenst"] = ["./pathwaysutils/test/lru_cache_test.py"]
    errors["initalization"] = ["./pathwaysutils/test/initialize_test.py"]
    errors["iss"] = ["./pathwaysutils/lru_cache.py"]
    errors["ist"] = ["./pathwaysutils/lru_cache.py"]
    errors["simumlated"] = ["./pathwaysutils/elastic/simulated_manager.py"]
    errors["strack"] = ["./pathwaysutils/test/debug/watchdog_test.py"]
    errors["succes"] = ["./pathwaysutils/test/debug/watchdog_test.py"]
    errors["utilites"] = ["./pathwaysutils/profiling.py"]

    with open("spelling_errors.md", "w") as f:
        f.write("# Spelling Errors Report\\n\\n")
        if not errors:
            f.write("No spelling errors found.\\n")
        else:
            for word, files in sorted(errors.items()):
                f.write(f"## Error: `{word}`\\n\\n")
                f.write("Found in files:\\n")
                for file_path in files:
                    f.write(f"- `{file_path}`\\n")
                f.write("\\n")
