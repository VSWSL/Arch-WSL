import os
import shutil
import subprocess
import sys

NAME = "ArchWSL"
PROJECT_SOLUTION_PATH = os.path.join(os.path.curdir, NAME + ".sln")

CLEAN_DIRS = [
    NAME + "\\x64",
    NAME + "\\ARM64",
    NAME + "-Appx\\x64",
    NAME + "-Appx\\ARM64",
    NAME + "-Appx\\BundleArtifacts",
    "x64\\Debug",
    "x64\\Release",
    "AppPackages",
]

CLEAN_FILES = [
    NAME + "-Appx\\" + NAME + "-Appx.vcxproj.user",
    NAME + "\\" + NAME + ".vcxproj.user",
    NAME + "\\MSG00409.bin",
]


def find_msbuild():
    """Find MSBuild in Visual Studio 2022, the last one with v143 tools for UWP."""
    program_files = os.environ.get("ProgramFiles(x86)") or os.environ["ProgramFiles"]
    vswhere = os.path.join(
        program_files, "Microsoft Visual Studio", "Installer", "vswhere.exe"
    )
    if os.path.exists(vswhere):
        found = subprocess.run(
            [
                vswhere,
                "-latest",
                "-version", "[17.0,18.0)",
                "-products", "*",
                "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                "-find", "MSBuild\\Current\\Bin\\MSBuild.exe",
            ],
            capture_output=True,
            text=True,
        ).stdout.splitlines()
        if found:
            return found[0]

    msbuild = shutil.which("MSBuild")
    if msbuild:
        return msbuild

    sys.exit(
        "MSBuild was not found. Install Visual Studio 2022 with the "
        "'Desktop development with C++' and 'Universal Windows Platform "
        "development' workloads."
    )


def main():
    target = "Build"
    config = "Debug"
    platform = "x64"
    thumbprint = None

    for arg in sys.argv[1:]:
        name, _, value = arg.partition("=")
        if name == "--target":
            target = value.capitalize()
        elif name == "--config":
            config = value.capitalize()
        elif name == "--platform":
            platform = value
        elif name == "--thumbprint":
            thumbprint = value
        else:
            sys.exit("Unknown argument: " + arg)

    command = [
        find_msbuild(),
        PROJECT_SOLUTION_PATH,
        "/t:" + target,
        "/m",
        "/nr:true",
        "/p:Configuration=" + config,
        "/p:Platform=" + platform,
    ]
    if thumbprint:
        command.append("/p:PackageCertificateThumbprint=" + thumbprint)

    print(" ".join(command), flush=True)
    exit_code = subprocess.call(command)

    if target == "Clean":
        for clean_dir in CLEAN_DIRS:
            if os.path.exists(clean_dir):
                shutil.rmtree(clean_dir)

        for clean_file in CLEAN_FILES:
            if os.path.exists(clean_file):
                os.remove(clean_file)

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
