# gothi-fmtx: modules for gothi (apps/n900-gothi) that control the FM transmitter of the N900 (fmtx-middleware). Targets and conventions: ../../mk/app.mk
override APP := gothi-fmtx
VERSION ?= 0.3.0
include ../../mk/app.mk

# the sources are in subdirectories, which the stamps of app.mk do not look at: the build (tests) and the package are redone when they change
$(ROOT)/build/stamps/gothi-fmtx-$(VERSION).built $(ROOT)/build/stamps/gothi-fmtx-$(VERSION)-$(REV).packaged: $(wildcard $(ROOT)/apps/gothi-fmtx/module/*/* $(ROOT)/apps/gothi-fmtx/tests/*.py)
