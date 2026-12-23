
import argparse
import ast
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKUP_ROOT = PROJECT_ROOT / "Backups" / "project_builder"

ALLOWED_EXTENSIONS = {
    ".py", ".md", ".txt", ".json", ".yaml", ".yml",
    ".ini", ".cfg", ".html", ".css", ".js", ".toml"
}

ALLOWED_SPECIAL_FILES = {
    ".gitignore", ".dockerignore", "LICENSE"
}


class AerialProjectBuilder:

    def validate_path(self, relative_path, directory=False):
        if not isinstance(relative_path, str) or not relative_path.strip():
            raise ValueError("A relative path is required.")

        path = Path(relative_path)

        if path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        target = (PROJECT_ROOT / path).resolve()

        try:
            target.relative_to(PROJECT_ROOT)
        except ValueError:
            raise ValueError("Paths must remain inside AERIAL AI.")

        if target == PROJECT_ROOT:
            raise ValueError("The project root cannot be a target.")

        protected = {
            PROJECT_ROOT / "Tools" / "project_builder.py",
            PROJECT_ROOT / "Tools" / "code_factory.py"
        }

        if target in protected:
            raise ValueError("Cannot overwrite a protected builder.")

        if not directory:
            if target.suffix not in ALLOWED_EXTENSIONS:
                if target.name not in ALLOWED_SPECIAL_FILES:
                    raise ValueError(
                        f"Unsupported file type: {target.name}"
                    )

        return target

    def validate_content(self, target, content):
        if not isinstance(content, str):
            raise ValueError(f"Content must be text: {target}")

        if target.suffix == ".py":
            try:
                ast.parse(content, filename=str(target))
            except SyntaxError as error:
                raise ValueError(
                    f"Python syntax error in {target}: "
                    f"line {error.lineno}: {error.msg}"
                )

        elif target.suffix == ".json":
            try:
                json.loads(content)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON in {target}: "
                    f"line {error.lineno}: {error.msg}"
                )

    def read_manifest(self):
        print("\nAERIAL PROJECT BUILDER")
        print("======================")
        print("Create directories with: DIR: path/name")
        print("Create files with: FILE: path/name.ext")
        print("Finish file content with: END_FILE")
        print("Finish the project with: AERIAL_END\n")

        directories = []
        files = {}
        current_file = None
        current_lines = []

        while True:
            try:
                line = input()
            except EOFError:
                break

            if line == "AERIAL_END":
                if current_file is not None:
                    raise ValueError("A file is missing END_FILE.")
                break

            if current_file is None:
                if not line.strip():
                    continue

                if line.startswith("DIR: "):
                    directories.append(line[5:].strip())

                elif line.startswith("FILE: "):
                    current_file = line[6:].strip()

                    if not current_file:
                        raise ValueError("A file path is missing.")

                    current_lines = []

                else:
                    raise ValueError(
                        "Expected DIR: or FILE: entry."
                    )

            elif line == "END_FILE":
                if current_file in files:
                    raise ValueError(
                        f"Duplicate file: {current_file}"
                    )

                files[current_file] = "\n".join(current_lines) + "\n"
                current_file = None
                current_lines = []

            else:
                current_lines.append(line)

        if not directories and not files:
            raise ValueError("The project manifest is empty.")

        return directories, files

    def remove_empty_directories(self, directories):
        for directory in sorted(
            directories,
            key=lambda item: len(item.parts),
            reverse=True
        ):
            try:
                directory.rmdir()
            except OSError:
                pass

    def build(self, directory_paths, file_sources, run_tests=True):
        directories = set()
        prepared = {}

        # Validate all requested directories.
        for relative_path in directory_paths:
            target = self.validate_path(relative_path, directory=True)

            if target in prepared:
                raise ValueError("A path cannot be both a file and directory.")

            directories.add(target)

        # Validate all files and their contents.
        for relative_path, content in file_sources.items():
            target = self.validate_path(relative_path)

            if target in prepared or target in directories:
                raise ValueError(f"Duplicate project path: {relative_path}")

            self.validate_content(target, content)
            prepared[target] = content

        # Ensure no file is used as another file's parent.
        for target in prepared:
            for parent in target.parents:
                if parent in prepared:
                    raise ValueError(
                        f"A file cannot also be a parent directory: {parent}"
                    )

        # Check existing filesystem conflicts before making changes.
        for directory in directories:
            if directory.exists() and not directory.is_dir():
                raise ValueError(
                    f"Directory path already belongs to a file: {directory}"
                )

        for target in prepared:
            if target.exists() and not target.is_file():
                raise ValueError(
                    f"File path already belongs to a directory: {target}"
                )

            for parent in target.parents:
                if parent != PROJECT_ROOT and parent.exists():
                    if not parent.is_dir():
                        raise ValueError(
                            f"Parent path is not a directory: {parent}"
                        )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        backup_folder = BACKUP_ROOT / timestamp

        targets = list(prepared)
        backed_up = {}
        created_directories = set()

        print("\nAERIAL PROJECT BUILDER")
        print("======================")
        print(f"Directories requested: {len(directories)}")
        print(f"Files prepared: {len(prepared)}")
        print("Content validation: PASSED")

        # Back up existing files before writing.
        for target in targets:
            if target.exists():
                backup = backup_folder / target.relative_to(PROJECT_ROOT)
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup)
                backed_up[target] = backup

        try:
            # Create requested directories and missing parents.
            for directory in sorted(
                directories,
                key=lambda item: len(item.parts)
            ):
                missing = []
                current = directory

                while current != PROJECT_ROOT and not current.exists():
                    missing.append(current)
                    current = current.parent

                for item in reversed(missing):
                    item.mkdir(exist_ok=True)
                    created_directories.add(item)

            # Create parent directories for every file.
            for target in targets:
                missing = []
                current = target.parent

                while current != PROJECT_ROOT and not current.exists():
                    missing.append(current)
                    current = current.parent

                for item in reversed(missing):
                    item.mkdir(exist_ok=True)
                    created_directories.add(item)

            # Write files using temporary files and atomic replacement.
            temporary_files = []

            try:
                for target, content in prepared.items():
                    with tempfile.NamedTemporaryFile(
                        mode="w",
                        encoding="utf-8",
                        newline="\n",
                        dir=target.parent,
                        suffix=".tmp",
                        delete=False
                    ) as temporary:
                        temporary.write(content)
                        temporary_files.append(
                            (Path(temporary.name), target)
                        )

                for temporary_path, target in temporary_files:
                    temporary_path.replace(target)

            finally:
                for temporary_path, _ in temporary_files:
                    temporary_path.unlink(missing_ok=True)

            print("\nProject structure created.")

            for directory in sorted(directories):
                print(f"  [DIR]  {directory.relative_to(PROJECT_ROOT)}")

            for target in targets:
                print(f"  [FILE] {target.relative_to(PROJECT_ROOT)}")

            if backed_up:
                print(f"\nBackups saved in: {backup_folder}")
            else:
                print("\nNo existing files needed backing up.")

            if run_tests:
                tests_directory = PROJECT_ROOT / "tests"

                if tests_directory.is_dir():
                    print("\nRunning AERIAL test suite...")

                    result = subprocess.run(
                        [
                            sys.executable,
                            "-m",
                            "unittest",
                            "discover",
                            "-s",
                            "tests",
                            "-v"
                        ],
                        cwd=PROJECT_ROOT
                    )

                    if result.returncode != 0:
                        raise RuntimeError(
                            "AERIAL tests failed."
                        )
                else:
                    print("\nNo tests directory found. Tests skipped.")

            print("\nProject generation successful.")
            return True

        except Exception as error:
            print(f"\nBUILD FAILED: {error}")
            print("Rolling back generated files...")

            for target in targets:
                if target in backed_up:
                    shutil.copy2(backed_up[target], target)
                else:
                    target.unlink(missing_ok=True)

            self.remove_empty_directories(created_directories)

            print("Rollback completed.")
            return False


def main():
    parser = argparse.ArgumentParser(
        description="AERIAL AI Project Builder"
    )

    parser.add_argument(
        "--no-tests",
        action="store_true",
        help="Skip automatic unit tests"
    )

    args = parser.parse_args()
    builder = AerialProjectBuilder()

    try:
        directories, files = builder.read_manifest()

        success = builder.build(
            directories,
            files,
            run_tests=not args.no_tests
        )

        sys.exit(0 if success else 1)

    except (ValueError, OSError) as error:
        print(f"\nERROR: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
