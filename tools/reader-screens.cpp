// Reader screens for bolovaat.com that match the app's App Store screenshots:
// the same note, the same tasks, one date, one time, one battery level.
#include "../../firmware/src/main.cpp"
#include <sys/stat.h>

SerialStub Serial; EspStub ESP; WiFiStub WiFi; MdnsStub MDNS;
BatteryMonitor::Status BatteryMonitor::next;
static unsigned long fakeMs = 0;
unsigned long millis() { return fakeMs; }
int digitalRead(int) { return HIGH; }
size_t Print::print(const String& s) { return write(s.c_str()); }
size_t Print::println(const String& s) { return println(s.c_str()); }

static void still(const char* name) {
    render();
    char path[128]; snprintf(path, sizeof path, "out/site/%s.pgm", name);
    FILE* f = fopen(path, "wb"); fprintf(f, "P5\n%d %d\n255\n", W, H);
    const uint8_t* b = canvas.getBuffer();
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) fputc((b[y * 100 + x / 8] >> (7 - x % 8)) & 1 ? 255 : 0, f);
    fclose(f);
}
static void post(void (*h)(), const char* body, const char* key = nullptr, const char* val = nullptr) {
    server.args.clear(); if (body) server.args["plain"] = body; if (key) server.args[key] = val; h();
}
static void at(long epoch) {
    char body[96]; snprintf(body, sizeof body, R"({"epoch":%ld,"offset":-300,"clock24":false})", epoch);
    post(handleTime, body);
}

int main() {
    mkdir("out", 0755); mkdir("out/site", 0755);
    Preferences::store()["tz"] = "-300";
    fakeMs = 15 * 3600000UL;
    setup();
    BatteryMonitor::next.charging = false; BatteryMonitor::next.percentage = 98; readBattery(true);
    post(handleStyle, R"({"font":"sans","size":"m","center":false,"nav":true})");
    const long DEC7_326PM = 1796675160;  // Mon, Dec 7 2026, 3:26 PM Eastern

    // Notes saved earlier.
    at(DEC7_326PM - 3 * 3600);
    const char* earlier[] = {
        "Weekend\nFarmers market, a long walk, fix the bike.",
        "Meeting moved to four thirty, send the deck before then.",
        "Remind me to call Nani at half past seven.",
    };
    for (const char* text : earlier) { post(handleTextPost, text); post(handleNotesNew, nullptr); }

    // The note on the phone in 01-notes.png, at 3:26 PM.
    at(DEC7_326PM);
    post(handleTextPost,
         "Morning notes. Finish the slides for Thursday, then send the draft to the team before lunch.\n\n"
         "Groceries: oat milk, eggs, basil, one lemon.\n\n"
         "Idea: open the talk with the reader on the desk and let the first line write itself as I speak.");
    still("notes");

    // All notes, with the morning note saved too.
    post(handleNotesSave, nullptr);
    openNoteList();
    still("all-notes");

    // The tasks on the phone in 02-tasks.png, at 3:24 PM.
    at(DEC7_326PM - 120);
    post(handleTodosPost, R"([{"t":"Review Python fundamentals","d":false},{"t":"Work on Bolovaat","d":false},{"t":"Read documentation","d":true},{"t":"Check emails","d":true}])");
    still("tasks");

    // A focus timer, same afternoon.
    at(DEC7_326PM);
    post(handleTimer, R"({"action":"start","seconds":1500,"label":"Focus"})");
    for (int i = 0; i < 23; i++) { fakeMs += 1000; loop(); }
    still("timer");
    return 0;
}
