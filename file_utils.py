import os
from config import STORAGE_DIR

def get_all(basedir: str):
    """
    Return full tree of files and directories under ./storage/basedir
    """
    base_path = os.path.join(STORAGE_DIR, basedir)
    if not os.path.exists(base_path):
        return {}

    def build_tree(path):
        tree = {"name": os.path.basename(path), "type": "directory", "children": []}
        try:
            for entry in os.scandir(path):
                if entry.is_dir():
                    tree["children"].append(build_tree(entry.path))
                else:
                    tree["children"].append({"name": entry.name, "type": "file"})
        except PermissionError:
            pass
        return tree

    return build_tree(base_path)


def get_directories(basedir: str):
    """
    Return a tree of only directories under ./storage/basedir
    """
    base_path = os.path.join(STORAGE_DIR, basedir)
    if not os.path.exists(base_path):
        return {}

    def build_dir_tree(path):
        tree = {"name": os.path.basename(path), "type": "directory", "children": []}
        try:
            for entry in os.scandir(path):
                if entry.is_dir():
                    tree["children"].append(build_dir_tree(entry.path))
        except PermissionError:
            pass
        return tree

    return build_dir_tree(base_path)