import { apiFetch } from "@/src/lib/api"
import { withErrorHandling } from "@/src/lib/route"

export const POST = withErrorHandling(async (request: Request) => {
    const body = await request.json()

    return apiFetch("/sets", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
    })
})
