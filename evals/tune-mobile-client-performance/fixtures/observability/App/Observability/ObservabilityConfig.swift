import MetricKit
import Sentry

enum ObservabilityConfig {
    static func start() {
        SentrySDK.start { options in
            options.dsn = Secrets.sentryDSN
            options.environment = BuildInfo.isTestFlight ? "testflight" : "production"
            options.tracesSampleRate = 0.2
            options.profilesSampleRate = 0.2
            options.sessionReplay.sessionSampleRate = 0.0
            options.sessionReplay.onErrorSampleRate = 1.0
            options.debug = true
            options.enableMetricKit = true
        }
    }
}
