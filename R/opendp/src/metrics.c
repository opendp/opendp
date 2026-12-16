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


static SEXP metrics___extrinsic_metric_descriptor_exec(void *data) {
    SEXP metric = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(metric);
    PROTECT(log);

    AnyMetric * c_metric = sexp_to_anymetricptr(metric);

    // Call library function.
    FfiResult_____ExtrinsicObject _result = opendp_metrics___extrinsic_metric_descriptor(c_metric);

    UNPROTECT(2);
    if(_result.tag == Err_____ExtrinsicObject)
        return(extract_error(_result.err));
    ExtrinsicObject* _return_value = _result.ok;
    return(owned_extrinsic_object_to_sexp(_return_value));
}

SEXP metrics___extrinsic_metric_descriptor(
    SEXP metric, SEXP log
) {
    SEXP args[] = {metric, log};
    return opendp_with_scope(metrics___extrinsic_metric_descriptor_exec, args);
}


static SEXP metrics___metric_equal_exec(void *data) {
    SEXP left = ((SEXP *)data)[0];
    SEXP right = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(left);
    PROTECT(right);
    PROTECT(log);

    AnyMetric * c_left = sexp_to_anymetricptr(left);
    AnyMetric * c_right = sexp_to_anymetricptr(right);

    // Call library function.
    FfiResult_____c_bool _result = opendp_metrics___metric_equal(c_left, c_right);

    UNPROTECT(3);
    if(_result.tag == Err_____c_bool)
        return(extract_error(_result.err));
    c_bool* _return_value = _result.ok;
    return(boolptr_to_sexp(_return_value));
}

SEXP metrics___metric_equal(
    SEXP left, SEXP right, SEXP log
) {
    SEXP args[] = {left, right, log};
    return opendp_with_scope(metrics___metric_equal_exec, args);
}


static SEXP metrics__absolute_distance_exec(void *data) {
    SEXP T = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(T);
    PROTECT(log);

    char * c_T = rt_to_string(T);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__absolute_distance(c_T);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__absolute_distance(
    SEXP T, SEXP log
) {
    SEXP args[] = {T, log};
    return opendp_with_scope(metrics__absolute_distance_exec, args);
}


static SEXP metrics__change_one_distance_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__change_one_distance();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__change_one_distance(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(metrics__change_one_distance_exec, args);
}


static SEXP metrics__discrete_distance_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__discrete_distance();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__discrete_distance(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(metrics__discrete_distance_exec, args);
}


static SEXP metrics__hamming_distance_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__hamming_distance();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__hamming_distance(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(metrics__hamming_distance_exec, args);
}


static SEXP metrics__insert_delete_distance_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__insert_delete_distance();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__insert_delete_distance(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(metrics__insert_delete_distance_exec, args);
}


static SEXP metrics__l01inf_distance_exec(void *data) {
    SEXP metric = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(metric);
    PROTECT(log);

    AnyMetric * c_metric = sexp_to_anymetricptr(metric);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__l01inf_distance(c_metric);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__l01inf_distance(
    SEXP metric, SEXP log
) {
    SEXP args[] = {metric, log};
    return opendp_with_scope(metrics__l01inf_distance_exec, args);
}


static SEXP metrics__l02inf_distance_exec(void *data) {
    SEXP metric = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(metric);
    PROTECT(log);

    AnyMetric * c_metric = sexp_to_anymetricptr(metric);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__l02inf_distance(c_metric);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__l02inf_distance(
    SEXP metric, SEXP log
) {
    SEXP args[] = {metric, log};
    return opendp_with_scope(metrics__l02inf_distance_exec, args);
}


static SEXP metrics__l1_distance_exec(void *data) {
    SEXP T = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(T);
    PROTECT(log);

    char * c_T = rt_to_string(T);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__l1_distance(c_T);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__l1_distance(
    SEXP T, SEXP log
) {
    SEXP args[] = {T, log};
    return opendp_with_scope(metrics__l1_distance_exec, args);
}


static SEXP metrics__l2_distance_exec(void *data) {
    SEXP T = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(T);
    PROTECT(log);

    char * c_T = rt_to_string(T);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__l2_distance(c_T);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__l2_distance(
    SEXP T, SEXP log
) {
    SEXP args[] = {T, log};
    return opendp_with_scope(metrics__l2_distance_exec, args);
}


static SEXP metrics__linf_distance_exec(void *data) {
    SEXP monotonic = ((SEXP *)data)[0];
    SEXP T = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(monotonic);
    PROTECT(T);
    PROTECT(log);

    char * c_T = rt_to_string(T);
    bool c_monotonic = asLogical(monotonic);

    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__linf_distance(c_monotonic, c_T);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__linf_distance(
    SEXP monotonic, SEXP T, SEXP log
) {
    SEXP args[] = {monotonic, T, log};
    return opendp_with_scope(metrics__linf_distance_exec, args);
}


static SEXP metrics__metric_debug_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyMetric * c_this = sexp_to_anymetricptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_metrics__metric_debug(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP metrics__metric_debug(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(metrics__metric_debug_exec, args);
}


static SEXP metrics__metric_distance_type_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyMetric * c_this = sexp_to_anymetricptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_metrics__metric_distance_type(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP metrics__metric_distance_type(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(metrics__metric_distance_type_exec, args);
}


static SEXP metrics__metric_type_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyMetric * c_this = sexp_to_anymetricptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_metrics__metric_type(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP metrics__metric_type(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(metrics__metric_type_exec, args);
}


static SEXP metrics__symmetric_distance_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMetric _result = opendp_metrics__symmetric_distance();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__symmetric_distance(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(metrics__symmetric_distance_exec, args);
}


static SEXP metrics__user_distance_exec(void *data) {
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
    FfiResult_____AnyMetric _result = opendp_metrics__user_distance(c_identifier, c_descriptor);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMetric)
        return(extract_error(_result.err));
    AnyMetric* _return_value = _result.ok;
    return(anymetricptr_to_sexp(_return_value, log));
}

SEXP metrics__user_distance(
    SEXP identifier, SEXP descriptor, SEXP log
) {
    SEXP args[] = {identifier, descriptor, log};
    return opendp_with_scope(metrics__user_distance_exec, args);
}

