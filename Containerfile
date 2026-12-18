FROM archlinux:latest AS base

# build staticfs dsks
RUN --mount=type=tmpfs,dst=/tmp \
    --mount=type=tmpfs,dst=/root \
    --mount=type=bind,src=scripts/build_staticfs.sh,dst=/build.sh \
    bash /build.sh

FROM scratch AS final

# copy over ambourne stuffs
COPY src /system_files/usr/lib/cherries

# copy over staticfs dsks
COPY --from=base /*.dsk /system_files/usr/lib/cherries/staticfs/

# copy over services
COPY services /system_files/usr/lib/systemd
