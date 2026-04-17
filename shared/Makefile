-include vendors/deps-pipelines/shared/Makefile.poetry

repository := ${REPOSITORY_URL}
project := ${PROJECT_NAME}
version := ${PROJECT_VERSION}
release_dir := $(RELEASE_DIR)
hash := $(shell git rev-parse HEAD)
tag = $(shell git describe || echo "latest")
date := $(shell date)
env := $(project)-$(version)
image_name := $(repository)/$(project)-$(version)/$(project)
namespace := $(NAMESPACE)
default:  help


define build_service
# args:
# 1: name of the image
# 2: path to the Dockerfile
# 3(optional): context to build from
# 4(optional): target to build in multistage build
# 5(optional): name of the image to get cache from in. If not provided 1st argument will be used
	docker pull $(image_name)-$1:latest || true
	docker build \
		--cache-from $(image_name)-$(if $5,$5,$1):latest \
		-t $(image_name)-$1:$(tag) \
		-t $(image_name)-$1:latest \
		-t $1:latest \
		-f $2 \
		--build-arg REPOSITORY_URL=$(repository) \
		--build-arg BUILD_HASH="$(hash)" \
		--build-arg BUILD_TAG="$(tag)" \
		--build-arg BUILD_DATE="$(date)" \
		$(if $4,--target $4,) \
		$(if $3,$3,.)
endef

define push_service
	docker push $(image_name)-$1:$(tag)
endef

define pull_service
	docker pull $(image_name)-$1:$(tag)
endef

new_version := $(version)
new_tag = $(tag)
new_image_prefix := $(repository)/$(project)-$(new_version)/$(project)-
new_image_prefix_release := $(repository)/$(project)-$(release_dir)/$(LAST_TAG)/$(project)-


define tag_service
	docker tag $(image_name)-$1:$(tag) $(new_image_prefix)$1:$(new_tag)
endef

.PHONY: tag-release
## Retag built services for save release images
tag-release:
	$(call tag_release,$(NO_DEV_DOCKER_IMAGE))
	$(call tag_release,$(NO_DEV_DOCKER_IMAGE)-migrator)
	$(call tag_release,$(NO_DEV_DOCKER_IMAGE)-nginx)

define tag_release
	@if docker image inspect $(image_name)-$1:$(tag) > /dev/null 2>&1; then \
		echo "Tagging $(image_name)-$1:$(tag) to $(new_image_prefix_release)$1:$(new_tag)"; \
 		docker tag $(image_name)-$1:$(tag) $(new_image_prefix_release)$1:$(new_tag); \
	else \
		echo "Image $(image_name)-$1:$(tag) does not exist, skipping..."; \
	fi
endef

.PHONY: tag-release-push
## Retag built services for release images
tag-release-push:
	$(call tag_release_push,$(NO_DEV_DOCKER_IMAGE))
	$(call tag_release_push,$(NO_DEV_DOCKER_IMAGE)-migrator)
	$(call tag_release_push,$(NO_DEV_DOCKER_IMAGE)-nginx)

define tag_release_push
	@if docker image inspect $(new_image_prefix_release)$1:$(new_tag) > /dev/null 2>&1; then \
		echo "Pushing $(new_image_prefix_release)$1:$(new_tag)"; \
		docker push $(new_image_prefix_release)$1:$(new_tag); \
	else \
		echo "Image $(new_image_prefix_release)$1:$(new_tag) does not exist locally, skipping push..."; \
	fi
endef

define cmd
	IMAGE_NAME=$(image_name) docker-compose
endef

.PHONY: help
# help: @ List available tasks on this project
help:
	@awk '/^[a-zA-Z\-\_0-9%:\\]+/ { \
          helpMessage = match(lastLine, /^## (.*)/); \
          if (helpMessage) { \
            helpCommand = $$1; \
            helpMessage = substr(lastLine, RSTART + 3, RLENGTH); \
      gsub("\\\\", "", helpCommand); \
      gsub(":+$$", "", helpCommand); \
            printf "  \x1b[32;01m%-35s\x1b[0m %s\n", helpCommand, helpMessage; \
          } \
        } \
        { lastLine = $$0 }' $(MAKEFILE_LIST) | sort -u
	@printf "\n"

.PHONY: clean
## Clean junk files
clean:
	find . -name \*.pyc -delete
	find . -name __pycache__ -exec rm -rf {} \;
