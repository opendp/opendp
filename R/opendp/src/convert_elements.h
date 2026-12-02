#include <Rinternals.h>
#include "opendp.h"

// transformation
AnyTransformation *sexp_to_anytransformationptr(SEXP data);
SEXP anytransformationptr_to_sexp(AnyTransformation *input, SEXP info);

// measurement
AnyMeasurement *sexp_to_anymeasurementptr(SEXP data);
SEXP anymeasurementptr_to_sexp(AnyMeasurement *input, SEXP info);

// odometer
AnyOdometer *sexp_to_anyodometerptr(SEXP data);
SEXP anyodometerptr_to_sexp(AnyOdometer *input, SEXP info);

// domain
AnyDomain *sexp_to_anydomainptr(SEXP data);
SEXP anydomainptr_to_sexp(AnyDomain *input, SEXP info);

// metric
AnyMetric *sexp_to_anymetricptr(SEXP data);
SEXP anymetricptr_to_sexp(AnyMetric *input, SEXP info);

// measure
AnyMeasure *sexp_to_anymeasureptr(SEXP data);
SEXP anymeasureptr_to_sexp(AnyMeasure *input, SEXP info);

// function
AnyFunction *sexp_to_anyfunctionptr(SEXP data);
SEXP anyfunctionptr_to_sexp(AnyFunction *input, SEXP info);

// Opaque AnyObject wrappers
AnyObject *sexp_to_opaque_ptr(SEXP data, const char *class_name);
SEXP opaque_ptr_to_sexp(AnyObject *input, const char *constructor);
