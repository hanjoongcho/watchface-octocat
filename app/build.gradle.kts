plugins {
    alias(libs.plugins.android.application)
}

// Release version. Matches the current watch face and can be overridden from the command line
// or CI, e.g. ./gradlew assembleRelease -PversionCode=14 -PversionName=0.2.10
val appVersionCode = findProperty("versionCode")?.toString()?.toIntOrNull() ?: 14
val appVersionName = findProperty("versionName")?.toString()?.takeIf { it.isNotBlank() } ?: "0.2.10"

// Release signing is enabled only when every keystore environment variable is present, so a
// local build without a keystore keeps working (it just produces an unsigned release APK).
val releaseSigningEnvironmentVariables = listOf(
    "ANDROID_KEYSTORE_PATH",
    "ANDROID_KEYSTORE_PASSWORD",
    "ANDROID_KEY_ALIAS",
    "ANDROID_KEY_PASSWORD",
)
val hasReleaseSigning = releaseSigningEnvironmentVariables.all {
    !System.getenv(it).isNullOrBlank()
}

android {
    // Watch Face Format bundles contain no code at all.
    enableKotlin = false

    namespace = "me.blog.korn123.watchface.octocat"
    compileSdk = 35

    defaultConfig {
        applicationId = "me.blog.korn123.watchface.octocat"
        // Watch Face Format version 2 ships with Wear OS 5 (Galaxy Watch 7).
        minSdk = 34
        targetSdk = 35
        versionCode = appVersionCode
        versionName = appVersionName
    }

    signingConfigs {
        if (hasReleaseSigning) {
            create("release") {
                storeFile = file(System.getenv("ANDROID_KEYSTORE_PATH"))
                storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("ANDROID_KEY_ALIAS")
                keyPassword = System.getenv("ANDROID_KEY_PASSWORD")
            }
        }
    }

    buildTypes {
        debug {
            isMinifyEnabled = false
        }
        release {
            isMinifyEnabled = false
            // Never strip resources: every drawable, font and raw XML here is content.
            isShrinkResources = false
            if (hasReleaseSigning) {
                signingConfig = signingConfigs.getByName("release")
            }
        }
    }
}
