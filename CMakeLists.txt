cmake_minimum_required(VERSION 3.20)
# 0.0.0 until the first merged release (docs/LAYOUT-NOTES.md, "Version"). This is the single source of the version:
# what the mod reports, what CI checks a release tag against, and the DLL's version resource.
project(trackloader VERSION 0.0.0 LANGUAGES C CXX RC)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()
if(NOT WIN32)
    message(FATAL_ERROR "Targets Windows. On Linux use -DCMAKE_TOOLCHAIN_FILE=cmake/mingw-w64-x86_64.cmake")
endif()

add_compile_definitions(_WIN32_WINNT=0x0A00 WIN32_LEAN_AND_MEAN NOMINMAX)
# CI builds with llvm-mingw (clang), as the other FH2 mods do. MSVC is not refused here, because suderek's loader is
# built with it today; which compilers we keep working is in docs/LAYOUT-NOTES.md, "Compiler".
if(NOT MSVC)
    add_compile_options(-Wall -Wno-missing-field-initializers -fms-extensions)
    add_compile_options("$<$<CONFIG:Release>:-O2;-ffunction-sections;-fdata-sections>")
    add_link_options("$<$<CONFIG:Release>:-Wl,--gc-sections;-s>")
    add_link_options(-static)
endif()

# The FH2 Mod Platform (git submodule): fh2mod.h, and the platform DLLs the zip ships.
add_subdirectory(platform)
configure_file(cmake/version.h.in ${CMAKE_BINARY_DIR}/generated/fh2_version.h)

# SQLite (public domain, loader/third_party/sqlite/VERSION.txt), to read the game database and GitHub's release
# list. Windows has its own (winsqlite3.dll), but Wine and Proton don't.
set(SQLITE_SRC loader/third_party/sqlite/sqlite3.c)
if(NOT MSVC)
    set_source_files_properties(${SQLITE_SRC} PROPERTIES COMPILE_OPTIONS "-w;-Os")
endif()
set_source_files_properties(${SQLITE_SRC} PROPERTIES
    COMPILE_DEFINITIONS "SQLITE_OMIT_LOAD_EXTENSION;SQLITE_DEFAULT_MEMSTATUS=0")
add_library(trackloader_sqlite STATIC ${SQLITE_SRC})
target_include_directories(trackloader_sqlite PUBLIC loader/third_party/sqlite)

# The mod: fh2-mods\TrackLoader.dll, from loader/src. track_collision_*.cpp are only built into their tests.
option(TRACKLOADER_BUILD_LOADER "Build TrackLoader.dll from loader/src" ON)
if(TRACKLOADER_BUILD_LOADER)
    add_library(trackloader SHARED
        loader/src/TrackLoader.cpp
        loader/src/track_info_overlay.cpp
        loader/src/track_version.rc)
    target_include_directories(trackloader PRIVATE loader/src ${CMAKE_BINARY_DIR}/generated)
    target_link_libraries(trackloader PRIVATE fh2mod_api trackloader_sqlite winhttp d3d11 dxgi user32 gdi32)
    # C++17, as suderek's build.bat: from C++20 u8"" literals are char8_t, which his string tables don't take.
    set_target_properties(trackloader PROPERTIES OUTPUT_NAME TrackLoader PREFIX "" CXX_STANDARD 17)
endif()

# The loader's native tests: cmake -DTRACKLOADER_TESTS=ON, one program per loader/tests/test_*.cpp, plus native_host,
# a stand-in host that loads the built DLL for world/tests/test_catalog_runtime.py (loader/tests/README.md).
option(TRACKLOADER_TESTS "Build the loader's tests" OFF)
if(TRACKLOADER_TESTS)
    file(GLOB LOADER_TESTS CONFIGURE_DEPENDS loader/tests/test_*.cpp loader/tests/native_host.cpp)
    foreach(test_source ${LOADER_TESTS})
        get_filename_component(test_name ${test_source} NAME_WE)
        add_executable(${test_name} ${test_source})
        target_include_directories(${test_name} PRIVATE loader/src loader/tests ${CMAKE_BINARY_DIR}/generated)
        target_link_libraries(${test_name} PRIVATE fh2mod_api trackloader_sqlite winhttp d3d11 d3d12 dxgi d3dcompiler
                              user32 gdi32 shell32 ole32)
        set_target_properties(${test_name} PROPERTIES CXX_STANDARD 17)
        # The tests are asserts: keep them in a Release build.
        target_compile_options(${test_name} PRIVATE "$<IF:$<BOOL:${MSVC}>,/UNDEBUG,-UNDEBUG>")
        file(READ ${test_source} test_text)
        if(NOT MSVC AND test_text MATCHES "wmain")
            target_link_options(${test_name} PRIVATE -municode)
        endif()
    endforeach()
    target_sources(test_trackloader PRIVATE loader/src/track_info_overlay.cpp)
    target_sources(test_collision_3d PRIVATE loader/src/track_collision_3d.cpp)
    target_sources(test_collision_d3d12 PRIVATE loader/src/track_collision_d3d12.cpp)
endif()
