
import argparse
import ast
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKUP_ROOT = PROJECT_ROOT / "Backups" / "code_factory"
FACTORY_FILE = Path(__file__).resolve()


class AerialCodeFactory:

    def validate_path(self, relative_path):
        path = Path(relative_path)

        if path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        if not relative_path.strip():
            raise ValueError("A file path is required.")

        target = (PROJECT_ROOT / path).resolve()

        try:
            target.relative_to(PROJECT_ROOT)
        except ValueError:
            raise ValueError("Files must remain inside the AERIAL AI project.")

        if target == PROJECT_ROOT:
            raise ValueError("The project directory is not a file.")

        if target == FACTORY_FILE:
            raise ValueError("The factory cannot overwrite itself.")

        if target.suffix != ".py":
            raise ValueError("Only Python (.py) files are supported.")

        return target

    def validate_code(self, path, source):
        try:
            ast.parse(source, filename=str(path))
        except SyntaxError as error:
            raise ValueError(
                f"Syntax error in {path}: line {error.lineno}: {error.msg}"
            )

    def read_single_file(self, path):
        print("\nPaste the Python code below.")
        print("Enter AERIAL_END on a separate line when finished.\n")

        lines = []

        while True:
            try:
                line = input()
            except EOFError:
                break

            if line == "AERIAL_END":
                break

            lines.append(line)

        return {path: "\n".join(lines) + "\n"}

    def read_batch(self):
        print("\nAERIAL CODE FACTORY: BATCH MODE")
        print("================================")
        print("Start each file with: FILE: relative/path.py")
        print("End each file with: END_FILE")
        print("Finish the complete batch with: AERIAL_END\n")

        files = {}
        current_path = None
        current_lines = []

        while True:
            try:
                line = input()
            except EOFError:
                break

            if line == "AERIAL_END":
                if current_path is not None:
                    raise ValueError(
                        "A file was not closed with END_FILE."
                    )
                break

            if current_path is None:
                if not line.startswith("FILE: "):
                    if not line.strip():
                        continue
                    raise ValueError(
                        "Expected FILE: relative/path.py"
                    )

                current_path = line[6:].strip()

                if not current_path:
                    raise ValueError("A file path is missing.")

                current_lines = []

            elif line == "END_FILE":
                if current_path in files:
                    raise ValueError(
                        f"Duplicate file entry: {current_path}"
                    )

                files[current_path] = "\n".join(current_lines) + "\n"
                current_path = None
                current_lines = []

            else:
                current_lines.append(line)

        if not files:
            raise ValueError("No files were provided.")

        return files

    def create_backups(self, targets, backup_folder):
        backup_folder.mkdir(parents=True, exist_ok=True)
        backed_up = {}

        for target in targets:
            if target.exists():
                if not target.is_file():
                    raise ValueError(
                        f"Target is not a regular file: {target}"
                    )

                relative = target.relative_to(PROJECT_ROOT)
                backup = backup_folder / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup)
                backed_up[target] = backup

        return backed_up

    def restore(self, targets, backed_up):
        print("\nRestoring previous project files...")

        for target in targets:
            if target in backed_up:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backed_up[target], target)
            else:
                target.unlink(missing_ok=True)

        print("Rollback completed.")

    def write_files(self, prepared):
        temporary_files = []

        try:
            for target, source in prepared.items():
                target.parent.mkdir(parents=True, exist_ok=True)

                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    newline="\n",
                    dir=target.parent,
                    suffix=".tmp",
                    delete=False
                ) as temporary:
                    temporary.write(source)
                    temporary_path = Path(temporary.name)

                temporary_files.append((temporary_path, target))

            for temporary_path, target in temporary_files:
                temporary_path.replace(target)

        finally:
            for temporary_path, _ in temporary_files:
                temporary_path.unlink(missing_ok=True)

    def run_tests(self):
        tests_directory = PROJECT_ROOT / "tests"

        if not tests_directory.is_dir():
            print("\nNo tests directory found. Test run skipped.")
            return True

        print("\nRunning AERIAL test suite...")
        print("============================")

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

        return result.returncode == 0

    def generate(self, file_sources, run_tests=True):
        prepared = {}

        # Validate every path and every source before changing anything.
        for relative_path, source in file_sources.items():
            target = self.validate_path(relative_path)

            if target in prepared:
                raise ValueError(f"Duplicate target: {relative_path}")

            if not isinstance(source, str):
                raise ValueError(f"Source must be text: {relative_path}")

            self.validate_code(target, source)
            prepared[target] = source

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        backup_folder = BACKUP_ROOT / timestamp
        targets = list(prepared)

        print("\nAERIAL CODE FACTORY")
        print("===================")
        print(f"Files prepared: {len(prepared)}")
        print("Python syntax: VALID")

        backed_up = self.create_backups(targets, backup_folder)

        try:
            self.write_files(prepared)

            print("\nFiles generated:")
            for target in targets:
                print(f"  {target.relative_to(PROJECT_ROOT)}")

            if backed_up:
                print(f"\nBackups saved in: {backup_folder}")
            else:
                print("\nNo previous files needed backing up.")

            if run_tests and not self.run_tests():
                self.restore(targets, backed_up)
                print("\nGeneration cancelled because tests failed.")
                return False

            print("\nGeneration successful.")
            if run_tests:
                print("Test suite: PASSED")

            return True

        except Exception:
            self.restore(targets, backed_up)
            raise


def main():
    parser = argparse.ArgumentParser(
        description="AERIAL AI Python Code Factory"
    )

    parser.add_argument(
        "path",
        nargs="?",
        help="Python file path for single-file mode"
    )

    parser.add_argument(
        "--batch",
        action="store_true",
        help="Generate multiple Python files in one operation"
    )

    parser.add_argument(
        "--no-tests",
        action="store_true",
        help="Skip automatic unit tests"
    )

    args = parser.parse_args()
    factory = AerialCodeFactory()

    try:
        if args.batch:
            if args.path:
                parser.error("Do not provide a path with --batch.")
            file_sources = factory.read_batch()

        elif args.path:
            file_sources = factory.read_single_file(args.path)

        else:
            parser.error("Provide a file path or use --batch.")

        success = factory.generate(
            file_sources,
            run_tests=not args.no_tests
        )

        sys.exit(0 if success else 1)

    except (ValueError, OSError) as error:
        print(f"\nERROR: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
