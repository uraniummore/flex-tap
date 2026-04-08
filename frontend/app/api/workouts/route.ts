import { apiFetch } from "@/src/lib/api"
import { withErrorHandling } from "@/src/lib/route"

export const POST = withErrorHandling(async (request: Request) => {
    const body = await request.json()

    return apiFetch("/workouts", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
    })
})

export const GET = withErrorHandling(async () =>
    apiFetch("/workouts", {
        headers: {
            "cache-control": "no-store",
        },
    }),
)
