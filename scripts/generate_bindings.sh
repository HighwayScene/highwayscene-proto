#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
generated_dir="$(mktemp -d)"
trap 'rm -rf "${generated_dir}"' EXIT

proto_files=(
  "highwayscene/common/calibration.proto"
  "highwayscene/data/pointcloud.proto"
  "highwayscene/frame.proto"
  "highwayscene/label/object.proto"
  "highwayscene/sensors/camera.proto"
  "highwayscene/sensors/lidar.proto"
)

python -m grpc_tools.protoc \
  --proto_path="${repo_root}/proto" \
  --python_betterproto_out="${generated_dir}" \
  "${proto_files[@]}"

for module in common data frame label sensors; do
  cp "${generated_dir}/highwayscene/${module}.py" "${repo_root}/src/highwayscene/${module}.py"
done

# betterproto 1.x emits one redundant package segment when compiling several
# sibling Protobuf packages together. Normalize those imports to the stable
# highwayscene module layout used by the published bindings.
sed -i 's/from \.highwayscene import /from . import /' \
  "${repo_root}/src/highwayscene/frame.py" \
  "${repo_root}/src/highwayscene/label.py" \
  "${repo_root}/src/highwayscene/sensors.py"
