cmake_minimum_required(VERSION 3.13)
project(lifeos_grpc_service CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ------------------------------------------------------------------------------
# 1. Подключение Userver через FetchContent (ThirdParty)
# ------------------------------------------------------------------------------
include(FetchContent)

# Скачиваем userver (стабильную версию или develop)
FetchContent_Declare(
    userver
    GIT_REPOSITORY https://github.com/userver-framework/userver.git
    GIT_TAG        develop  # Или конкретный тег, например v2.0
)

# Опции сборки userver (включаем только нужное, чтобы ускорить сборку)
set(USERVER_FEATURE_GRPC ON CACHE BOOL "" FORCE)
set(USERVER_FEATURE_UTEST ON CACHE BOOL "" FORCE)
set(USERVER_FEATURE_POSTGRES OFF CACHE BOOL "" FORCE)
set(USERVER_FEATURE_REDIS OFF CACHE BOOL "" FORCE)
set(USERVER_FEATURE_MONGO OFF CACHE BOOL "" FORCE)
set(USERVER_FEATURE_CLICKHOUSE OFF CACHE BOOL "" FORCE)
set(USERVER_FEATURE_RABBITMQ OFF CACHE BOOL "" FORCE)

message(STATUS "Downloading and configuring userver...")
FetchContent_MakeAvailable(userver)

# ------------------------------------------------------------------------------
# 2. Генерация кода из .proto
# ------------------------------------------------------------------------------
# userver предоставляет удобный макрос для генерации
# Указываем путь к proto файлу относительно текущего CMakeLists.txt
set(PROTO_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../proto")

userver_add_grpc_library(${PROJECT_NAME}-proto
    PROTOS "${PROTO_DIR}/metrics.proto"
    INCLUDE_DIRECTORIES "${CMAKE_CURRENT_SOURCE_DIR}/.."
)

# ------------------------------------------------------------------------------
# 3. Исполняемый файл сервера
# ------------------------------------------------------------------------------
add_executable(${PROJECT_NAME}-server
    src/main.cpp
    src/service.cpp
)

# Линковка
target_link_libraries(${PROJECT_NAME}-server
    PRIVATE
    userver::core
    userver::grpc
    ${PROJECT_NAME}-proto
)

# Копируем конфиг рядом с бинарником
file(COPY "config.yaml" DESTINATION "${CMAKE_CURRENT_BINARY_DIR}")

message(STATUS "Build setup complete for ${PROJECT_NAME}")



add_executable(${PROJECT_NAME}-client src/client.cpp)

target_link_libraries(${PROJECT_NAME}-client
    PRIVATE
    ${PROJECT_NAME}-proto  # Линкуем сгенерированный код
    userver::grpc          # Или просто gRPC++, если без userver в клиенте
)
