// Auto-generated. Do not edit.
#include <R.h>
#include <Rmath.h>
#include <R_ext/Boolean.h>
#include <R_ext/Rdynload.h>
#include <Rdefines.h>
#include <Rinternals.h>
#include <R_ext/Complex.h>

#include "convert.h"
#include "convert_elements.h"
#include "Ropendp.h"
#include "opendp.h"
#include "opendp_extras.h"
#include "ownership.h"


static SEXP internal___binary_search_exec(void *data) {
    SEXP predicate = ((SEXP *)data)[0];
    SEXP lower = ((SEXP *)data)[1];
    SEXP upper = ((SEXP *)data)[2];
    SEXP return_sign = ((SEXP *)data)[3];
    SEXP T = ((SEXP *)data)[4];
    SEXP T_predicate = ((SEXP *)data)[5];
    SEXP T_lower = ((SEXP *)data)[6];
    SEXP T_upper = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(predicate);
    PROTECT(lower);
    PROTECT(upper);
    PROTECT(return_sign);
    PROTECT(T);
    PROTECT(T_predicate);
    PROTECT(T_lower);
    PROTECT(T_upper);
    PROTECT(log);

    char * c_T = rt_to_string(T);
    char * c_T_predicate = rt_to_string(T_predicate);
    char * c_T_lower = rt_to_string(T_lower);
    char * c_T_upper = rt_to_string(T_upper);
    CallbackFn c_predicate = sexp_to_callbackfn(predicate, c_T_predicate);
    void * c_lower = sexp_to_voidptr(lower, T_lower);
    void * c_upper = sexp_to_voidptr(upper, T_upper);
    bool c_return_sign = asLogical(return_sign);

    // Call library function.
    FfiResult_____AnyObject _result = opendp_internal___binary_search(&c_predicate, c_lower, c_upper, c_return_sign, c_T);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyObject)
        return(extract_error(_result.err));
    AnyObject* _return_value = _result.ok;
    return(owned_anyobjectptr_to_sexp(_return_value));
}

SEXP internal___binary_search(
    SEXP predicate, SEXP lower, SEXP upper, SEXP return_sign, SEXP T, SEXP T_predicate, SEXP T_lower, SEXP T_upper, SEXP log
) {
    SEXP args[] = {predicate, lower, upper, return_sign, T, T_predicate, T_lower, T_upper, log};
    return opendp_with_scope(internal___binary_search_exec, args);
}


static SEXP internal___exponential_bounds_search_exec(void *data) {
    SEXP predicate = ((SEXP *)data)[0];
    SEXP T = ((SEXP *)data)[1];
    SEXP T_predicate = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(predicate);
    PROTECT(T);
    PROTECT(T_predicate);
    PROTECT(log);

    char * c_T = rt_to_string(T);
    char * c_T_predicate = rt_to_string(T_predicate);
    CallbackFn c_predicate = sexp_to_callbackfn(predicate, c_T_predicate);

    // Call library function.
    FfiResult_____AnyObject _result = opendp_internal___exponential_bounds_search(&c_predicate, c_T);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyObject)
        return(extract_error(_result.err));
    AnyObject* _return_value = _result.ok;
    return(owned_anyobjectptr_to_sexp(_return_value));
}

SEXP internal___exponential_bounds_search(
    SEXP predicate, SEXP T, SEXP T_predicate, SEXP log
) {
    SEXP args[] = {predicate, T, T_predicate, log};
    return opendp_with_scope(internal___exponential_bounds_search_exec, args);
}


static SEXP internal___extrinsic_distance_exec(void *data) {
    SEXP identifier = ((SEXP *)data)[0];
    SEXP descriptor = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(identifier);
    PROTECT(descriptor);
    PROTECT(log);

    char * c_identifier = Rf_isNull(identifier) ? NULL : (char *)CHAR(STRING_ELT(identifier, 0));
    ExtrinsicObject * c_descriptor = sexp_to_extrinsicobjectptr(descriptor);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_internal___extrinsic_distance(c_identifier, c_descriptor);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP internal___extrinsic_distance(
    SEXP identifier, SEXP descriptor, SEXP log
) {
    SEXP args[] = {identifier, descriptor, log};
    return opendp_with_scope(internal___extrinsic_distance_exec, args);
}


static SEXP internal___extrinsic_divergence_exec(void *data) {
    SEXP identifier = ((SEXP *)data)[0];
    SEXP descriptor = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(identifier);
    PROTECT(descriptor);
    PROTECT(log);

    char * c_identifier = Rf_isNull(identifier) ? NULL : (char *)CHAR(STRING_ELT(identifier, 0));
    ExtrinsicObject * c_descriptor = sexp_to_extrinsicobjectptr(descriptor);

    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_internal___extrinsic_divergence(c_identifier, c_descriptor);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP internal___extrinsic_divergence(
    SEXP identifier, SEXP descriptor, SEXP log
) {
    SEXP args[] = {identifier, descriptor, log};
    return opendp_with_scope(internal___extrinsic_divergence_exec, args);
}


static SEXP internal___extrinsic_domain_exec(void *data) {
    SEXP identifier = ((SEXP *)data)[0];
    SEXP member = ((SEXP *)data)[1];
    SEXP descriptor = ((SEXP *)data)[2];
    SEXP T_member = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(identifier);
    PROTECT(member);
    PROTECT(descriptor);
    PROTECT(T_member);
    PROTECT(log);

    char * c_T_member = rt_to_string(T_member);
    char * c_identifier = Rf_isNull(identifier) ? NULL : (char *)CHAR(STRING_ELT(identifier, 0));
    CallbackFn c_member = sexp_to_callbackfn(member, c_T_member);
    ExtrinsicObject * c_descriptor = sexp_to_extrinsicobjectptr(descriptor);

    // Call library function.
    FfiResult_____AnyDomain _result = opendp_internal___extrinsic_domain(c_identifier, &c_member, c_descriptor);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyDomain)
        return(extract_error(_result.err));
    AnyDomain* _return_value = _result.ok;
    return(anydomainptr_to_sexp(_return_value, log));
}

SEXP internal___extrinsic_domain(
    SEXP identifier, SEXP member, SEXP descriptor, SEXP T_member, SEXP log
) {
    SEXP args[] = {identifier, member, descriptor, T_member, log};
    return opendp_with_scope(internal___extrinsic_domain_exec, args);
}


static SEXP internal___make_measurement_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP function = ((SEXP *)data)[3];
    SEXP privacy_map = ((SEXP *)data)[4];
    SEXP TO = ((SEXP *)data)[5];
    SEXP T_function = ((SEXP *)data)[6];
    SEXP T_privacy_map = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(function);
    PROTECT(privacy_map);
    PROTECT(TO);
    PROTECT(T_function);
    PROTECT(T_privacy_map);
    PROTECT(log);

    char * c_TO = rt_to_string(TO);
    char * c_T_function = rt_to_string(T_function);
    char * c_T_privacy_map = rt_to_string(T_privacy_map);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    CallbackFn c_function = sexp_to_callbackfn(function, c_T_function);
    CallbackFn c_privacy_map = sexp_to_callbackfn(privacy_map, c_T_privacy_map);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_internal___make_measurement(c_input_domain, c_input_metric, c_output_measure, &c_function, &c_privacy_map, c_TO);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP internal___make_measurement(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP function, SEXP privacy_map, SEXP TO, SEXP T_function, SEXP T_privacy_map, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, function, privacy_map, TO, T_function, T_privacy_map, log};
    return opendp_with_scope(internal___make_measurement_exec, args);
}


static SEXP internal___make_transformation_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_domain = ((SEXP *)data)[2];
    SEXP output_metric = ((SEXP *)data)[3];
    SEXP function = ((SEXP *)data)[4];
    SEXP stability_map = ((SEXP *)data)[5];
    SEXP T_function = ((SEXP *)data)[6];
    SEXP T_stability_map = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_domain);
    PROTECT(output_metric);
    PROTECT(function);
    PROTECT(stability_map);
    PROTECT(T_function);
    PROTECT(T_stability_map);
    PROTECT(log);

    char * c_T_function = rt_to_string(T_function);
    char * c_T_stability_map = rt_to_string(T_stability_map);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyDomain * c_output_domain = sexp_to_anydomainptr(output_domain);
    AnyMetric * c_output_metric = sexp_to_anymetricptr(output_metric);
    CallbackFn c_function = sexp_to_callbackfn(function, c_T_function);
    CallbackFn c_stability_map = sexp_to_callbackfn(stability_map, c_T_stability_map);

    // Call library function.
    FfiResult_____AnyTransformation _result = opendp_internal___make_transformation(c_input_domain, c_input_metric, c_output_domain, c_output_metric, &c_function, &c_stability_map);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyTransformation)
        return(extract_error(_result.err));
    AnyTransformation* _return_value = _result.ok;
    return(anytransformationptr_to_sexp(_return_value, log));
}

SEXP internal___make_transformation(
    SEXP input_domain, SEXP input_metric, SEXP output_domain, SEXP output_metric, SEXP function, SEXP stability_map, SEXP T_function, SEXP T_stability_map, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_domain, output_metric, function, stability_map, T_function, T_stability_map, log};
    return opendp_with_scope(internal___make_transformation_exec, args);
}


static SEXP internal___new_pure_function_exec(void *data) {
    SEXP function = ((SEXP *)data)[0];
    SEXP TO = ((SEXP *)data)[1];
    SEXP T_function = ((SEXP *)data)[2];
    SEXP log = ((SEXP *)data)[3];
    // Convert arguments to c types.
    PROTECT(function);
    PROTECT(TO);
    PROTECT(T_function);
    PROTECT(log);

    char * c_TO = rt_to_string(TO);
    char * c_T_function = rt_to_string(T_function);
    CallbackFn c_function = sexp_to_callbackfn(function, c_T_function);

    // Call library function.
    FfiResult_____AnyFunction _result = opendp_internal___new_pure_function(&c_function, c_TO);

    UNPROTECT(4);
    if(_result.tag == Err_____AnyFunction)
        return(extract_error(_result.err));
    AnyFunction* _return_value = _result.ok;
    return(anyfunctionptr_to_sexp(_return_value, log));
}

SEXP internal___new_pure_function(
    SEXP function, SEXP TO, SEXP T_function, SEXP log
) {
    SEXP args[] = {function, TO, T_function, log};
    return opendp_with_scope(internal___new_pure_function_exec, args);
}

