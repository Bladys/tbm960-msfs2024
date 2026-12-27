#!/bin/bash
# compile.sh : fabrique TBM960_Radar.wasm avec le compilateur du kit officiel (le projet Visual Studio n'est pas necessaire)
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/radar" || exit 1; K="C:/MSFS 2024 SDK/WASM"; C="/c/MSFS 2024 SDK/WASM/llvm/bin/clang-cl.exe"; D=travail; L="$K/wasi-sysroot/lib/wasm32-wasi"
F=(--driver-mode=g++ -c -O3 -DNDEBUG --target=wasm32-unknown-wasi --sysroot="$K/wasi-sysroot" -I"$K/include" -std=c++17 -D_MSFS_WASM=1 -D__wasi__ -D_LIBCPP_HAS_NO_THREADS -D_WINDLL -D_MBCS -mthread-model single -fno-exceptions -fno-rtti -fms-extensions -fvisibility=hidden -ffunction-sections -fdata-sections -fno-threadsafe-statics)
"$C" "${F[@]}" -Wall -Wno-unused-function -o $D/radar.o src/radar.cpp || exit 1
"$C" "${F[@]}" -w -o $D/nanovg.o "$K/src/MSFS/Render/nanovg.cpp" || exit 1
"/c/MSFS 2024 SDK/WASM/llvm/bin/wasm-ld.exe" --no-entry --allow-undefined --export-dynamic --export-table --gc-sections -O3 --strip-debug -z stack-size=262144 \
 --export=malloc --export=free --export=mallinfo --export=mchunkit_begin --export=mchunkit_next --export=get_pages_state --export=mark_decommit_pages --export=__wasm_call_ctors --export=GetSimConnectVersion --export=GetExtensionVersionBuffer --export=GetExtensionVersion \
 $D/radar.o $D/nanovg.o --whole-archive "$K/WasmVersions/MSFS_WasmVersions.a" --no-whole-archive -L"$L" -lc++ -lc++abi -lc "$L/libclang_rt.builtins-wasm32.a" -o $D/TBM960_Radar.wasm || exit 1
ls -la $D/TBM960_Radar.wasm
