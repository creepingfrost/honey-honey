plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "cz.honeyhoney.workstation"
    compileSdk = 35

    defaultConfig {
        applicationId = "cz.honeyhoney.workstation"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
    }
}
