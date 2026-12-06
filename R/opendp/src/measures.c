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


static SEXP measures___approximate_divergence_get_inner_measure_exec(void *data) {
    SEXP privacy_measure = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(privacy_measure);
    PROTECT(log);

    AnyMeasure * c_privacy_measure = sexp_to_anymeasureptr(privacy_measure);

    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures___approximate_divergence_get_inner_measure(c_privacy_measure);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures___approximate_divergence_get_inner_measure(
    SEXP privacy_measure, SEXP log
) {
    SEXP args[] = {privacy_measure, log};
    return opendp_with_scope(measures___approximate_divergence_get_inner_measure_exec, args);
}


static SEXP measures___extrinsic_measure_descriptor_exec(void *data) {
    SEXP measure = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(measure);
    PROTECT(log);

    AnyMeasure * c_measure = sexp_to_anymeasureptr(measure);

    // Call library function.
    FfiResult_____ExtrinsicObject _result = opendp_measures___extrinsic_measure_descriptor(c_measure);

    UNPROTECT(2);
    if(_result.tag == Err_____ExtrinsicObject)
        return(extract_error(_result.err));
    ExtrinsicObject* _return_value = _result.ok;
    return(owned_extrinsic_object_to_sexp(_return_value));
}

SEXP measures___extrinsic_measure_descriptor(
    SEXP measure, SEXP log
) {
    SEXP args[] = {measure, log};
    return opendp_with_scope(measures___extrinsic_measure_descriptor_exec, args);
}


static SEXP measures___measure_equal_exec(void *data) {
    SEXP left = ((SEXP *)data)[0];
    SEXP right = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(left);
    PROTECT(right);
    PROTECT(log);

    AnyMeasure * c_left = sexp_to_anymeasureptr(left);
    AnyMeasure * c_right = sexp_to_anymeasureptr(right);

    // Call library function.
    FfiResult_____c_bool _result = opendp_measures___measure_equal(c_left, c_right);

    UNPROTECT(3);
    if(_result.tag == Err_____c_bool)
        return(extract_error(_result.err));
    c_bool* _return_value = _result.ok;
    return(boolptr_to_sexp(_return_value));
}

SEXP measures___measure_equal(
    SEXP left, SEXP right, SEXP log
) {
    SEXP args[] = {left, right, log};
    return opendp_with_scope(measures___measure_equal_exec, args);
}


static SEXP measures__approximate_exec(void *data) {
    SEXP measure = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(measure);
    PROTECT(log);

    AnyMeasure * c_measure = sexp_to_anymeasureptr(measure);

    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures__approximate(c_measure);

    UNPROTECT(2);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__approximate(
    SEXP measure, SEXP log
) {
    SEXP args[] = {measure, log};
    return opendp_with_scope(measures__approximate_exec, args);
}


static SEXP measures__fixed_smoothed_max_divergence_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures__fixed_smoothed_max_divergence();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__fixed_smoothed_max_divergence(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(measures__fixed_smoothed_max_divergence_exec, args);
}


static SEXP measures__max_divergence_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures__max_divergence();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__max_divergence(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(measures__max_divergence_exec, args);
}


static SEXP measures__measure_debug_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyMeasure * c_this = sexp_to_anymeasureptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_measures__measure_debug(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP measures__measure_debug(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(measures__measure_debug_exec, args);
}


static SEXP measures__measure_distance_type_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyMeasure * c_this = sexp_to_anymeasureptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_measures__measure_distance_type(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP measures__measure_distance_type(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(measures__measure_distance_type_exec, args);
}


static SEXP measures__measure_type_exec(void *data) {
    SEXP this = ((SEXP *)data)[0];
    SEXP log = ((SEXP *)data)[1];
    // Convert arguments to c types.
    PROTECT(this);
    PROTECT(log);

    AnyMeasure * c_this = sexp_to_anymeasureptr(this);

    // Call library function.
    FfiResult_____c_char _result = opendp_measures__measure_type(c_this);

    UNPROTECT(2);
    if(_result.tag == Err_____c_char)
        return(extract_error(_result.err));
    c_char* _return_value = _result.ok;
    return(charptr_to_sexp(_return_value));
}

SEXP measures__measure_type(
    SEXP this, SEXP log
) {
    SEXP args[] = {this, log};
    return opendp_with_scope(measures__measure_type_exec, args);
}


static SEXP measures__new_privacy_profile_exec(void *data) {
    SEXP curve = ((SEXP *)data)[0];
    SEXP T_curve = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(curve);
    PROTECT(T_curve);
    PROTECT(log);

    char * c_T_curve = rt_to_string(T_curve);
    CallbackFn c_curve = sexp_to_callbackfn(curve, c_T_curve);

    // Call library function.
    FfiResult_____AnyObject _result = opendp_measures__new_privacy_profile(&c_curve);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyObject)
        return(extract_error(_result.err));
    AnyObject* _return_value = _result.ok;
    return(owned_anyobjectptr_to_sexp(_return_value));
}

SEXP measures__new_privacy_profile(
    SEXP curve, SEXP T_curve, SEXP log
) {
    SEXP args[] = {curve, T_curve, log};
    return opendp_with_scope(measures__new_privacy_profile_exec, args);
}


static SEXP measures__renyi_divergence_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures__renyi_divergence();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__renyi_divergence(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(measures__renyi_divergence_exec, args);
}


static SEXP measures__smoothed_max_divergence_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures__smoothed_max_divergence();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__smoothed_max_divergence(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(measures__smoothed_max_divergence_exec, args);
}


static SEXP measures__user_divergence_exec(void *data) {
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
    FfiResult_____AnyMeasure _result = opendp_measures__user_divergence(c_identifier, c_descriptor);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__user_divergence(
    SEXP identifier, SEXP descriptor, SEXP log
) {
    SEXP args[] = {identifier, descriptor, log};
    return opendp_with_scope(measures__user_divergence_exec, args);
}


static SEXP measures__zero_concentrated_divergence_exec(void *data) {
    SEXP log = ((SEXP *)data)[0];
    // No arguments to convert to c types.
    PROTECT(log);
    // Call library function.
    FfiResult_____AnyMeasure _result = opendp_measures__zero_concentrated_divergence();

    UNPROTECT(1);
    if(_result.tag == Err_____AnyMeasure)
        return(extract_error(_result.err));
    AnyMeasure* _return_value = _result.ok;
    return(anymeasureptr_to_sexp(_return_value, log));
}

SEXP measures__zero_concentrated_divergence(
    SEXP log
) {
    SEXP args[] = {log};
    return opendp_with_scope(measures__zero_concentrated_divergence_exec, args);
}

