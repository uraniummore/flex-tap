import { apiFetch } from "@/src/lib/api"
import { withErrorHandling } from "@/src/lib/route"

export const DELETE = withErrorHandling(async (
    _: Request,
    { params }: { params: { exerciseId: string } },
) => {
    const { exerciseId } = await params
    await apiFetch(`/exercises/${exerciseId}`, {
        method: "DELETE",
    })

    return { success: true }
})
