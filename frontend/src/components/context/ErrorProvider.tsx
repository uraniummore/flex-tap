"use client"

import { createContext, useState } from "react"

type AppError = {
    title: string
    details?: string
}

type ErrorContextType = {
    errors: AppError[]
    addError: (error: AppError) => void
    clearErrors: () => void
}

export const ErrorContext = createContext<ErrorContextType>({
    errors: [],
    addError: () => {},
    clearErrors: () => {},
})

const ErrorProvider = ({ children }: { children: React.ReactNode }) => {
    const [errors, setErrors] = useState<AppError[]>([])

    const addError = (error: AppError) => setErrors(oldErrors => [...oldErrors, error])

    const clearErrors = () => setErrors([])

    return (
        <ErrorContext.Provider value={{ errors, addError, clearErrors }}>
            {children}
        </ErrorContext.Provider>
    )
}

export default ErrorProvider
