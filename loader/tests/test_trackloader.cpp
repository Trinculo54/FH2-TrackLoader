#include "TrackLoader.cpp"
#include <cassert>
#include <cstddef>

static FH2ModInfo g_info;
static std::vector<std::string> g_logs;
static FH2Mod* Register(const FH2ModInfo* info) {
    g_info = *info;
    return reinterpret_cast<FH2Mod*>(&g_info);
}
static void TestLog(FH2Mod*, const char* text) { g_logs.emplace_back(text); }
static int AddCommand(FH2Mod*, const char*, const char*, FH2CommandFn, void*) { return 1; }

int wmain(int argc, wchar_t** argv) {
    int id = 0;
    assert(CustomId(L"10000", &id) && id == 10000);
    assert(!CustomId(L"549", &id));
    assert(!CustomId(L"2147483648", &id));
    assert(!CustomId(L"10000tail", &id));
    assert(MediaName(L"TopGearCPS"));
    assert(!MediaName(L"..\\Anthem"));
    assert(!MediaName(L"1TopGear"));
    assert(!MediaName(L""));
    float vector[3] = {};
    assert(Vector(L"1,2,3", vector) && vector[0] == 1 && vector[2] == 3);
    assert(!Vector(L"1,2", vector));
    assert(!Vector(L"1,2,3tail", vector));
    assert(!Vector(L"nan,2,3", vector));
    assert(!Vector(L"1,inf,3", vector));
    FH2ModApi api = {};
    api.size = sizeof api;
    api.api_version = 10;
    if (argc != 2 && argc != 3) {
        puts("skipped: needs an Azimuth folder with a built pack (loader/tests/README.md)");
        return 77;
    }
    api.azimuth_dir = argv[1];
    api.game_dir = L"C:\\Test\\Mount";
    api.register_mod = Register;
    api.log = TestLog;
    api.add_command = AddCommand;
    std::wstring manifest = std::wstring(argv[1]) + L"\\fh2-mods\\CustomTracks\\TopGear\\track.ini";
    if (GetFileAttributesW(manifest.c_str()) == INVALID_FILE_ATTRIBUTES)
        manifest = std::wstring(argv[1]) + L"\\fh2-mods\\TrackPacks\\TopGear\\track.ini";
    assert(GetFileAttributesW(manifest.c_str()) != INVALID_FILE_ATTRIBUTES);
    wchar_t state[32] = {}, legacyEnabled[16] = {}, enabled[16] = {};
    GetPrivateProfileStringW(L"Track", L"State", L"", state, 32, manifest.c_str());
    GetPrivateProfileStringW(L"Experimental", L"SessionOnly", L"", legacyEnabled, 16, manifest.c_str());
    GetPrivateProfileStringW(L"Experimental", L"Enabled", legacyEnabled, enabled, 16, manifest.c_str());
    const bool armed = !wcscmp(state, L"experimental") && !wcscmp(enabled, L"1");
    api.size = static_cast<uint32_t>(offsetof(FH2ModApi, add_page_text) - 1);
    assert(fh2mod_init(&api) == 0);
    assert(!g_info.name);
    api.size = static_cast<uint32_t>(offsetof(FH2ModApi, add_page_text));
    assert(fh2mod_init(&api) == 0);
    assert(g_info.offline_only == 1);
    if (armed) {
        assert(g_tracks.empty());
        const auto verified = std::find_if(g_logs.begin(), g_logs.end(), [argc, argv](const std::string& line) {
            std::string prefix = "track 10000: verified and pinned ";
            if (argc == 3) prefix += std::to_string(_wtoi(argv[2])) + " custom media files";
            return line.find(prefix) != std::string::npos;
        });
        const auto refused = std::find_if(g_logs.begin(), g_logs.end(), [](const std::string& line) {
            return line.find("experimental pack refused: invalid experimental manifest, registration hash or unavailable services")
                != std::string::npos;
        });
        assert(verified != g_logs.end() && refused != g_logs.end());
        char reply[1024] = {};
        Commands(nullptr, "status", "", reply, sizeof reply);
        assert(strstr(reply, "local_dlc_packs=0") && strstr(reply, "registered_tracks=0"));
        Commands(nullptr, "travel", "10000", reply, sizeof reply);
        assert(!strncmp(reply, "error:", 6));
        puts("Armed track preflight passed and activation was refused without platform services.");
        return 0;
    }
    assert(g_tracks.size() == 1);
    assert(g_tracks[0].id == 10000 && g_tracks[0].environmentId == 10000);
    assert(g_tracks[0].mediaName == "TopGearCPS");
    if (argc == 3) {
        assert(g_tracks[0].media);
        assert(g_tracks[0].media->Count() == static_cast<size_t>(_wtoi(argv[2])));
    }
    g_tracks.push_back({10001, "Legacy", "unfinished", 0, "", nullptr, nullptr, false});
    char reply[1024] = {};
    Commands(nullptr, "pack", "10000", reply, sizeof reply);
    assert(strstr(reply, "delivery=mod-managed"));
    assert(strstr(reply, "registration=disabled"));
    assert(strstr(reply, "physical_media=C:\\Test\\Mount\\mediaoverride\\tracks\\TopGearCPS"));
    assert(strstr(reply, "file_mount=disabled"));
    Commands(nullptr, "pack", "10001", reply, sizeof reply);
    assert(strstr(reply, "delivery=diagnostic"));
    Commands(nullptr, "status", "", reply, sizeof reply);
    assert(strstr(reply, "local_dlc_packs=1"));
    assert(strstr(reply, "registered_tracks=0"));
    Commands(nullptr, "travel", "10000", reply, sizeof reply);
    assert(!strncmp(reply, "error:", 6));
    Commands(nullptr, "travel", "9999999999999999999999", reply, sizeof reply);
    assert(!strncmp(reply, "error:", 6));
    puts("TrackLoaderCPS local DLC catalog tests passed; no SQL/files/hooks applied.");
}
