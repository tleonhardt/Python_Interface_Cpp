#pragma once

#include <string>

class Logger {
public:
    virtual ~Logger() = default;
    virtual void log(int level, const std::string& message) = 0;
};

// Borrow the logger for this call. Python retains ownership of its subclass.
inline void emit_message(Logger& logger, int level, const std::string& message) {
    logger.log(level, message);
}
