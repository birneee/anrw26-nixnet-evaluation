.ONESHELL:

NS = 0 1 2 4 8 16 32 64 128 256 512
RUNS = 10
RUN_INDICES = $(shell seq $(RUNS))

all: check-root $(foreach n,$(NS),out/bash-$(n) out/nixnet-$(n) out/mininet-$(n) out/containerlab-$(n))
	chown -R $(SUDO_USER) out/ || true

all-mem: check-root $(foreach n,$(NS),out/bash-$(n)-mem out/nixnet-$(n)-mem out/mininet-$(n)-mem out/containerlab-$(n)-mem)
	chown -R $(SUDO_USER) out/ || true

.PHONY: check-root
check-root:
	@[ "$(shell id -u)" = "0" ] || (echo "Run with sudo: sudo make"; exit 1)

# $(1)=n, $(2)=tool, $(3)=build cmd (unused), $(4)=run cmd, $(5)=run index
define timing-run-rule
out/$(2)-$(1)/$(5): out/$(2)-$(1)/.warmup
	[ -d "$$@" ] && exit 0 || true
	mkdir -p $$@
	until udevadm settle; do systemctl reset-failed systemd-udevd.service || true; systemctl restart systemd-udevd; until udevadm control --ping 2>/dev/null; do sleep 0.1; done; done
	start=$$$$(date +%s%N); \
	$(4) >"$$@/stdout" 2>"$$@/stderr"; \
	rc=$$$$?; \
	echo $$$$(( $$$$(date +%s%N) - $$$$start )) >"$$@/time"; \
	exit $$$$rc
endef

# $(1)=n, $(2)=tool, $(3)=build cmd, $(4)=run cmd
define timing-rule
out/$(2)-$(1)/.warmup: | check-root
	[ -d "$$@" ] && exit 0 || true
	mkdir -p $$@
	$(if $(3),($(3)))
	start=$$$$(date +%s%N); \
echo $$$$(( $$$$(date +%s%N) - $$$$start )) >"$$@/time"

$(foreach i,$(RUN_INDICES),$(eval $(call timing-run-rule,$(1),$(2),$(3),$(4),$(i))))

out/$(2)-$(1): $(foreach i,$(RUN_INDICES),out/$(2)-$(1)/$(i))
endef

# $(1)=n, $(2)=tool, $(3)=build cmd (unused), $(4)=run cmd, $(5)=run index
define mem-run-rule
out/$(2)-$(1)-mem/$(5): out/$(2)-$(1)-mem/.warmup
	[ -d "$$@" ] && exit 0 || true
	mkdir -p $$@
	until udevadm settle; do systemctl reset-failed systemd-udevd.service || true; systemctl restart systemd-udevd; until udevadm control --ping 2>/dev/null; do sleep 0.1; done; done
	systemd-run --quiet --scope --property=MemoryAccounting=yes -- \
		sh -c 'CGPATH=$$$$(grep "^0::" /proc/self/cgroup | cut -d: -f3); \
		       $(4) >"$$@/stdout" 2>"$$@/stderr"; \
		       rc=$$$$?; \
		       cat /sys/fs/cgroup$$$$CGPATH/memory.peak >"$$@/memory"; \
		       exit $$$$rc' \
		sh $$@
endef

# $(1)=n, $(2)=tool, $(3)=build cmd, $(4)=run cmd
define mem-rule
out/$(2)-$(1)-mem/.warmup: | check-root
	[ -d "$$@" ] && exit 0 || true
	mkdir -p $$@
	$(if $(3),($(3)))
	systemd-run --quiet --scope --property=MemoryAccounting=yes -- \
		sh -c 'CGPATH=$$$$(grep "^0::" /proc/self/cgroup | cut -d: -f3); \
		       $(4) >"$$@/stdout" 2>"$$@/stderr"; \
		       rc=$$$$?; \
		       cat /sys/fs/cgroup$$$$CGPATH/memory.peak >"$$@/memory"; \
		       exit $$$$rc' \
		sh $$@

$(foreach i,$(RUN_INDICES),$(eval $(call mem-run-rule,$(1),$(2),$(3),$(4),$(i))))

out/$(2)-$(1)-mem: $(foreach i,$(RUN_INDICES),out/$(2)-$(1)-mem/$(i))
endef

# $(1)=n, $(2)=tool, $(3)=build cmd, $(4)=run cmd
define tool-rules
$(eval $(call timing-rule,$(1),$(2),$(3),$(4)))
$(eval $(call mem-rule,$(1),$(2),$(3),$(4)))
endef

# $(1)=n, $(2)=run index
define containerlab-mem-run-rule
out/containerlab-$(1)-mem/$(2): out/containerlab-$(1)-mem/.warmup
	[ -d "$$@" ] && exit 0 || true
	mkdir -p $$@
	[ -z "$$$$(docker ps -q)" ] || (echo "Docker containers already running" >&2; exit 1)
	systemctl reset-failed docker.service || true
	systemctl restart docker
	until docker info >/dev/null 2>&1; do sleep 0.5; done
	docker network rm clab 2>/dev/null || true
	until udevadm settle; do systemctl reset-failed systemd-udevd.service || true; systemctl restart systemd-udevd; until udevadm control --ping 2>/dev/null; do sleep 0.1; done; done
	systemd-run --quiet --scope --property=MemoryAccounting=yes -- \
		sh -c 'CGPATH=$$$$(grep "^0::" /proc/self/cgroup | cut -d: -f3); \
		       N=$(1) containerlab/result/bin/setup >"$$@/stdout" 2>"$$@/stderr"; \
		       scope=$$$$(cat /sys/fs/cgroup$$$$CGPATH/memory.peak); \
		       docker=$$$$(cat /sys/fs/cgroup/system.slice/docker.service/memory.peak); \
		       echo $$$$((scope + docker)) >"$$@/memory"' \
		sh $$@
endef

# $(1)=n
define containerlab-mem-rule
out/containerlab-$(1)-mem/.warmup: | check-root
	[ -d "$$@" ] && exit 0 || true
	mkdir -p $$@
	(cd containerlab && nix build)
	[ -z "$$$$(docker ps -q)" ] || (echo "Docker containers already running" >&2; exit 1)
	systemctl reset-failed docker.service || true
	systemctl restart docker
	until docker info >/dev/null 2>&1; do sleep 0.5; done
	docker network rm clab 2>/dev/null || true
	systemd-run --quiet --scope --property=MemoryAccounting=yes -- \
		sh -c 'CGPATH=$$$$(grep "^0::" /proc/self/cgroup | cut -d: -f3); \
		       N=$(1) containerlab/result/bin/setup >"$$@/stdout" 2>"$$@/stderr"; \
		       scope=$$$$(cat /sys/fs/cgroup$$$$CGPATH/memory.peak); \
		       docker=$$$$(cat /sys/fs/cgroup/system.slice/docker.service/memory.peak); \
		       echo $$$$((scope + docker)) >"$$@/memory"' \
		sh $$@

$(foreach i,$(RUN_INDICES),$(eval $(call containerlab-mem-run-rule,$(1),$(i))))

out/containerlab-$(1)-mem: $(foreach i,$(RUN_INDICES),out/containerlab-$(1)-mem/$(i))
endef

$(foreach n,$(NS),$(call tool-rules,$(n),bash,cd bash && nix build,N=$(n) bash/result/bin/setup))
$(foreach n,$(NS),$(call tool-rules,$(n),nixnet,,nix run ./nixnet#n$(n)))
$(foreach n,$(NS),$(call tool-rules,$(n),mininet,cd mininet && nix build,N=$(n) mininet/result/bin/setup))
$(foreach n,$(NS),$(eval $(call timing-rule,$(n),containerlab,cd containerlab && nix build && (systemctl reset-failed docker.service || true; systemctl restart docker; until docker info >/dev/null 2>&1; do sleep 0.5; done; docker network rm clab 2>/dev/null || true),N=$(n) containerlab/result/bin/setup))$(eval $(call containerlab-mem-rule,$(n))))
