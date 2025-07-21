# SBOM

Generating SBOM

# Setup before start

The project is based on CycloneDX SBOM format.

Support languages: **Python, Golang, Java, C/C++**

Things you must do before start:

1. Install requirements based on your language.
    - **Python**: run `pip install cyclonedx-bom` in your project directory.
    - **Java**: make sure you have maven in your environment.
    - **Golang**: make sure you have go in your environment and run `go install github.com/ozonru/cyclonedx-go/cmd/cyclonedx-go@latest`
    - **C/C++**: make sure you have conan in your python environment and conanfile in your project(run `pip install conan`). Run `pip install cyclonedx-conan`.
2. Install requirements of this project: `pip install -r requirements.txt`

# Run SBOM generator in CLI

go to /src and run `python main.py [project_directory] --language=[language]`

The result will be in your project directory with the name `sbom.json`.
