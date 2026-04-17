# DEPS Core Pipelines 

## Description
DEPS Core - common package that shares interfaces, entities 
and other packages that could be applied all over the project.

## Requirements

* [Docker](https://www.docker.com/).
* [Docker Compose](https://docs.docker.com/compose/install/).
* [Poetry](https://python-poetry.org/) for Python package and environment management.

## Installing
First you need to setup env variables.
To do that run
```console
make install
```

Then open `.env` file and edit required variables.

This service could be installed as separate package, e.g. inside docker or as dependency for other services.

```console
poetry install
```

This service could also be extended with extra dependencies, 
such as different implementations of OCR engines and storages.

Available extras:
- `deps-storage-file`
- `deps-storage-gcp`

To install it, run:
```console
poetry install \
    -E deps-storage-file \
    -E deps-storage-gcp \
```

## How to migrate to new DEPS-CORE
1. Update dependencies to import from deps_core package
2. Use `OCRControllerService` and `StorageControllerService` to initialize OCR engine and file storage.
3. Rework settings usage to use pydantic settings instead of dict.
4. Install poetry in your dockerfile and install package using poetry.
5. If you need to connect to a database, create your own `PostgresStorage` class to use it inside your service

If you need to use OCR engine you can import OCRControllerService from deps_core.domain.services 
OCRControllerService is used to send requests to the deps-ocr api, get json response
and turn it into a list of TextLines or raises an exception if something goes wrong.

If you need to use file storage explicitly, you can import them from:
- `file storage`: `deps_storage_file`
- `gcp storage`: `deps_storage_gcp`
  
## Local development

### General workflow

By default, the dependencies are managed with [Poetry](https://python-poetry.org/), go there and install it.

You can install all the dependencies with:

```console
$ poetry install
```

Then you can start a shell session with the new environment with:

```console
$ poetry shell
```

Now you are ready to develop project locally.

## How to use API services

There are several classes that you can import and use to send requests to APIs of different services. 

### TableService

Use it to extract tables from file.  
  
Import `TableService` and create an instance:
```
from deps_core.domain.services import TableService

table_service = TableService(
            tables_api_url="https://dev-host/api/tables",
            verify_ssl=False
        )
        
# tables_api_url - Table Service API url
# verify_ssl (optional) - Enable SSL certificates checking during requests (default value is True)
```
You can also use environment variables. 
See [environment variables](#using-environment-variables) for more info.  
  
Call `help(TableService)` to see docstrings for all available methods.

#### Example: extracting tables from file

```
path_to_file = "tables_data.jpg"  # path to the file with tables

# open the file in binary mode and pass its content to the service method:
with open(path_to_file, "rb") as f:
    tables = table_service.detect_extract_tables_from_file(
                file=f,
                ocr_engine="TESSERACT",
                table_detection_engine="DEPS_DETECTOR",
                language="eng"
            )

print(tables)
                
# file - file content with tables to be extracted
# ocr_engine - OCR engine used in extraction
# table_detection_engine - engine used in table detection
# language - language of tables data
```

### OCRService

Use it to extract text from file.  
  
Import `OCRService` and create an instance:
```
from deps_core.domain.services import OCRService

ocr_service = OCRService(
            ocr_service_url="https://dev-host/api/ocr/v2/extract-text/",
            verify_ssl=False
        )
        
# ocr_service_url - OCR Service API url (use only v2)
# verify_ssl (optional) - enable SSL certificates checking during requests (default value is True)
```
You can also use environment variables. 
See [environment variables](#using-environment-variables) for more info.  
  
Call `help(OCRService)` to see docstrings for all available methods.

#### Example: extract text from file

```
path_to_file = "text_data.jpg"  # path to the file with text data

# open the file in binary mode and pass its content to the service method:
with open(path_to_file, "rb") as f:
    text_lines = ocr_service.extract_text(
                image=f,
                ocr_engine="TESSERACT",
                language="eng"
            )

print(text_lines)
                
# file - file content with text to be extracted
# ocr_engine (optional) - OCR engine used in extraction
# language (optional) - language of tables data
```


### OMRService

Use it for extracting values(True or False) from checkboxes

Import OMRService and create an instance

```
from deps_core.domain.services import OMRService

omr_service = OMRService(
                omr_service_url='https://dev-host',
                verify_ssl=False
                )

# omr_service_url - OMR Service API url
# verify_ssl (optional) - Enable SSL certificates checking during requests (default value is True)               
```

Call `help(OMRService)` to see docstrings for all available methods.

#### Example: extract values from file
```
path_to_file = "checkmark.jpg"  # path to the file with data

# open the file in binary mode and pass its content to the service method:
with open(path_to_file, "rb") as f:
    value_checkbox = omr_service.classify_from_file(image=f)

print(value_checkbox)
# image - file content to be exracted
```

### StorageService
Use it to work with files from FileStorage.  
  
Import `StorageControllerService` and create an instance:
```
from deps_core.domain.services import StorageControllerService

storage_service = StorageControllerService(
            file_storage_url="https://dev-host/api/storage/v1/file",
            verify_ssl=False,
            storage="FILE_STORAGE",
        )
        
# file_storage_url - File Storage API url
# verify_ssl - enable SSL certificates checking during requests (default is False)
# storage - Storage name. Will be used by default in all requests
```
You can also use environment variables. 
See [environment variables](#using-environment-variables) for more info.  
  
Call `help(StorageControllerService)` to see docstrings for all available methods.

#### Example: upload file to File Storage

```
path_to_file = "data.jpg"  # path to the file you need to upload

storage_path = storage_service.upload_file(
            file_path="uploaded_data.jpg",
            source_path=path_to_file
        )
        
print(storage_path)
                
# file_path - path to the file in File Storage where file content will be uploaded to
# source_path - path to the file you need to upload
```

### Using environment variables

You can use settings object to load environment variables. 
Set the following basic variables (you can run these lines in Linux/Mac terminal):
```console
export AUTH_VERIFY_SSL=False

# Table Service
export TABLES_API_URL=https://dev-host/api/tables

# OCR Service
export OCR_API_URL=https://dev-host/api/ocr/v2/extract-text/

# OMR Service
export OMR_API_URL=https://dev-host

# Storage Service
export FILE_STORAGE_URL=https://dev-host/api/storage/v1/file
```

After that you can create `settings` object and pass it to the service constructor, for example:
```
from deps_core.settings import Settings

settings = Settings()
table_service = TableService(
            tables_api_url=settings.tables_api_url,
            verify_ssl=settings.auth.verify_ssl
        )
```

Go to `settings.py` in `deps_core` and see all available settings.  
  
You can also load all variables at once from `env.dev.env` file. 
Add new variables to the file or edit existing ones, go to `src` folder and run:

```
set -o allexport
source ../env.dev.env
set +o allexport 
```
