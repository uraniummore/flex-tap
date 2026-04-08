import { apiFetch } from "@/src/lib/api"
import { withErrorHandling } from "@/src/lib/route"

export const DELETE = withErrorHandling(async (_: Request, { params }: { params: { setId: string } }) => {
    const { setId } = await params
    await apiFetch(`/sets/${setId}`, {
        method: "DELETE",
    })

    return { success: true }
})
