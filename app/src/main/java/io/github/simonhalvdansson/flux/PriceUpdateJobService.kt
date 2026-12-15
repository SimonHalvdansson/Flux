package io.github.simonhalvdansson.flux

import android.app.job.JobParameters
import android.app.job.JobService
import android.util.Log

class PriceUpdateJobService : JobService() {
    private var workerThread: Thread? = null

    // or use an Executor

    override fun onStartJob(params: JobParameters): Boolean {
        Log.d(TAG, "onStartJob: beginning background fetch")

        // Return true to tell system "we're doing work in another thread"
        workerThread =
            Thread({
                doBackgroundWork()
                // Finished
                jobFinished(params, false)
            })
        workerThread?.start()

        return true
    }

    override fun onStopJob(params: JobParameters): Boolean {
        // Called if the job must be stopped prematurely
        if (workerThread != null) {
            workerThread?.interrupt()
        }
        return true // reschedule?
    }

    private fun doBackgroundWork() {
        PriceRepository.refreshCachedPrices(getApplicationContext())
        Log.d(TAG, "Data fetched and stored")
    }

    companion object {
        const private val TAG: String = "PriceUpdateJobService"
        const val KEY_SELECTED_AREA: String = "selected_area"
        const val KEY_SELECTED_COUNTRY: String = "selected_country"
        const val KEY_APPLY_STROMSTOTTE: String = "apply_stromstotte"
        const val KEY_APPLY_VAT: String = "apply_vat"
        const val KEY_CHART_MODE: String = "chart_mode"
        const val KEY_API_ERROR: String = "api_error"
        const val KEY_PRICE_DISPLAY_STYLE: String = "price_display_style"
    }
}
