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


static SEXP measurements__make_alp_queryable_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP scale = ((SEXP *)data)[2];
    SEXP total_limit = ((SEXP *)data)[3];
    SEXP value_limit = ((SEXP *)data)[4];
    SEXP size_factor = ((SEXP *)data)[5];
    SEXP alpha = ((SEXP *)data)[6];
    SEXP CI = ((SEXP *)data)[7];
    SEXP T_value_limit = ((SEXP *)data)[8];
    SEXP T_size_factor = ((SEXP *)data)[9];
    SEXP T_alpha = ((SEXP *)data)[10];
    SEXP log = ((SEXP *)data)[11];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(scale);
    PROTECT(total_limit);
    PROTECT(value_limit);
    PROTECT(size_factor);
    PROTECT(alpha);
    PROTECT(CI);
    PROTECT(T_value_limit);
    PROTECT(T_size_factor);
    PROTECT(T_alpha);
    PROTECT(log);

    char * c_CI = rt_to_string(CI);
    char * c_T_value_limit = rt_to_string(T_value_limit);
    char * c_T_size_factor = rt_to_string(T_size_factor);
    char * c_T_alpha = rt_to_string(T_alpha);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_scale = Rf_asReal(scale);
    void * c_total_limit = sexp_to_voidptr(total_limit, CI);
    void * c_value_limit = sexp_to_voidptr(value_limit, T_value_limit);
    void * c_size_factor = sexp_to_voidptr(size_factor, T_size_factor);
    void * c_alpha = sexp_to_voidptr(alpha, T_alpha);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_alp_queryable(c_input_domain, c_input_metric, c_scale, c_total_limit, c_value_limit, c_size_factor, c_alpha);

    UNPROTECT(12);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_alp_queryable(
    SEXP input_domain, SEXP input_metric, SEXP scale, SEXP total_limit, SEXP value_limit, SEXP size_factor, SEXP alpha, SEXP CI, SEXP T_value_limit, SEXP T_size_factor, SEXP T_alpha, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, scale, total_limit, value_limit, size_factor, alpha, CI, T_value_limit, T_size_factor, T_alpha, log};
    return opendp_with_scope(measurements__make_alp_queryable_exec, args);
}


static SEXP measurements__make_canonical_noise_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP d_in = ((SEXP *)data)[2];
    SEXP d_out = ((SEXP *)data)[3];
    SEXP T_d_out = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(d_in);
    PROTECT(d_out);
    PROTECT(T_d_out);
    PROTECT(log);

    char * c_T_d_out = rt_to_string(T_d_out);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_d_in = Rf_asReal(d_in);
    AnyObject * c_d_out = sexp_to_anyobjectptr_temp(d_out, T_d_out);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_canonical_noise(c_input_domain, c_input_metric, c_d_in, c_d_out);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_canonical_noise(
    SEXP input_domain, SEXP input_metric, SEXP d_in, SEXP d_out, SEXP T_d_out, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, d_in, d_out, T_d_out, log};
    return opendp_with_scope(measurements__make_canonical_noise_exec, args);
}


static SEXP measurements__make_gaussian_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP scale = ((SEXP *)data)[2];
    SEXP k = ((SEXP *)data)[3];
    SEXP MO = ((SEXP *)data)[4];
    SEXP T_k = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(scale);
    PROTECT(k);
    PROTECT(MO);
    PROTECT(T_k);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_T_k = rt_to_string(T_k);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_scale = Rf_asReal(scale);
    void * c_k = sexp_to_voidptr(k, T_k);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_gaussian(c_input_domain, c_input_metric, c_scale, c_k, c_MO);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_gaussian(
    SEXP input_domain, SEXP input_metric, SEXP scale, SEXP k, SEXP MO, SEXP T_k, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, scale, k, MO, T_k, log};
    return opendp_with_scope(measurements__make_gaussian_exec, args);
}


static SEXP measurements__make_gaussian_threshold_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP scale = ((SEXP *)data)[2];
    SEXP threshold = ((SEXP *)data)[3];
    SEXP k = ((SEXP *)data)[4];
    SEXP MO = ((SEXP *)data)[5];
    SEXP TV = ((SEXP *)data)[6];
    SEXP T_k = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(scale);
    PROTECT(threshold);
    PROTECT(k);
    PROTECT(MO);
    PROTECT(TV);
    PROTECT(T_k);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_TV = rt_to_string(TV);
    char * c_T_k = rt_to_string(T_k);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_scale = Rf_asReal(scale);
    void * c_threshold = sexp_to_voidptr(threshold, TV);
    void * c_k = sexp_to_voidptr(k, T_k);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_gaussian_threshold(c_input_domain, c_input_metric, c_scale, c_threshold, c_k, c_MO);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_gaussian_threshold(
    SEXP input_domain, SEXP input_metric, SEXP scale, SEXP threshold, SEXP k, SEXP MO, SEXP TV, SEXP T_k, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, scale, threshold, k, MO, TV, T_k, log};
    return opendp_with_scope(measurements__make_gaussian_threshold_exec, args);
}


static SEXP measurements__make_geometric_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP scale = ((SEXP *)data)[2];
    SEXP bounds = ((SEXP *)data)[3];
    SEXP MO = ((SEXP *)data)[4];
    SEXP T = ((SEXP *)data)[5];
    SEXP OptionT = ((SEXP *)data)[6];
    SEXP log = ((SEXP *)data)[7];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(scale);
    PROTECT(bounds);
    PROTECT(MO);
    PROTECT(T);
    PROTECT(OptionT);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_T = rt_to_string(T);
    char * c_OptionT = rt_to_string(OptionT);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_scale = Rf_asReal(scale);
    AnyObject * c_bounds = sexp_to_anyobjectptr_temp(bounds, OptionT);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_geometric(c_input_domain, c_input_metric, c_scale, c_bounds, c_MO);

    UNPROTECT(8);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_geometric(
    SEXP input_domain, SEXP input_metric, SEXP scale, SEXP bounds, SEXP MO, SEXP T, SEXP OptionT, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, scale, bounds, MO, T, OptionT, log};
    return opendp_with_scope(measurements__make_geometric_exec, args);
}


static SEXP measurements__make_laplace_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP scale = ((SEXP *)data)[2];
    SEXP k = ((SEXP *)data)[3];
    SEXP MO = ((SEXP *)data)[4];
    SEXP T_k = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(scale);
    PROTECT(k);
    PROTECT(MO);
    PROTECT(T_k);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_T_k = rt_to_string(T_k);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_scale = Rf_asReal(scale);
    void * c_k = sexp_to_voidptr(k, T_k);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_laplace(c_input_domain, c_input_metric, c_scale, c_k, c_MO);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_laplace(
    SEXP input_domain, SEXP input_metric, SEXP scale, SEXP k, SEXP MO, SEXP T_k, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, scale, k, MO, T_k, log};
    return opendp_with_scope(measurements__make_laplace_exec, args);
}


static SEXP measurements__make_laplace_threshold_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP scale = ((SEXP *)data)[2];
    SEXP threshold = ((SEXP *)data)[3];
    SEXP k = ((SEXP *)data)[4];
    SEXP MO = ((SEXP *)data)[5];
    SEXP TV = ((SEXP *)data)[6];
    SEXP T_k = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(scale);
    PROTECT(threshold);
    PROTECT(k);
    PROTECT(MO);
    PROTECT(TV);
    PROTECT(T_k);
    PROTECT(log);

    char * c_MO = rt_to_string(MO);
    char * c_TV = rt_to_string(TV);
    char * c_T_k = rt_to_string(T_k);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_scale = Rf_asReal(scale);
    void * c_threshold = sexp_to_voidptr(threshold, TV);
    void * c_k = sexp_to_voidptr(k, T_k);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_laplace_threshold(c_input_domain, c_input_metric, c_scale, c_threshold, c_k, c_MO);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_laplace_threshold(
    SEXP input_domain, SEXP input_metric, SEXP scale, SEXP threshold, SEXP k, SEXP MO, SEXP TV, SEXP T_k, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, scale, threshold, k, MO, TV, T_k, log};
    return opendp_with_scope(measurements__make_laplace_threshold_exec, args);
}


static SEXP measurements__make_noise_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP scale = ((SEXP *)data)[3];
    SEXP k = ((SEXP *)data)[4];
    SEXP T_k = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(scale);
    PROTECT(k);
    PROTECT(T_k);
    PROTECT(log);

    char * c_T_k = rt_to_string(T_k);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    double c_scale = Rf_asReal(scale);
    void * c_k = sexp_to_voidptr(k, T_k);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_noise(c_input_domain, c_input_metric, c_output_measure, c_scale, c_k);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_noise(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP scale, SEXP k, SEXP T_k, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, scale, k, T_k, log};
    return opendp_with_scope(measurements__make_noise_exec, args);
}


static SEXP measurements__make_noise_threshold_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP scale = ((SEXP *)data)[3];
    SEXP threshold = ((SEXP *)data)[4];
    SEXP k = ((SEXP *)data)[5];
    SEXP TV = ((SEXP *)data)[6];
    SEXP T_k = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(scale);
    PROTECT(threshold);
    PROTECT(k);
    PROTECT(TV);
    PROTECT(T_k);
    PROTECT(log);

    char * c_TV = rt_to_string(TV);
    char * c_T_k = rt_to_string(T_k);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    double c_scale = Rf_asReal(scale);
    void * c_threshold = sexp_to_voidptr(threshold, TV);
    void * c_k = sexp_to_voidptr(k, T_k);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_noise_threshold(c_input_domain, c_input_metric, c_output_measure, c_scale, c_threshold, c_k);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_noise_threshold(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP scale, SEXP threshold, SEXP k, SEXP TV, SEXP T_k, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, scale, threshold, k, TV, T_k, log};
    return opendp_with_scope(measurements__make_noise_threshold_exec, args);
}


static SEXP measurements__make_noisy_max_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP scale = ((SEXP *)data)[3];
    SEXP negate = ((SEXP *)data)[4];
    SEXP log = ((SEXP *)data)[5];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(scale);
    PROTECT(negate);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    double c_scale = Rf_asReal(scale);
    bool c_negate = asLogical(negate);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_noisy_max(c_input_domain, c_input_metric, c_output_measure, c_scale, c_negate);

    UNPROTECT(6);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_noisy_max(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP scale, SEXP negate, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, scale, negate, log};
    return opendp_with_scope(measurements__make_noisy_max_exec, args);
}


static SEXP measurements__make_noisy_top_k_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP k = ((SEXP *)data)[3];
    SEXP scale = ((SEXP *)data)[4];
    SEXP negate = ((SEXP *)data)[5];
    SEXP log = ((SEXP *)data)[6];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(k);
    PROTECT(scale);
    PROTECT(negate);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    size_t c_k = (size_t)Rf_asInteger(k);
    double c_scale = Rf_asReal(scale);
    bool c_negate = asLogical(negate);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_noisy_top_k(c_input_domain, c_input_metric, c_output_measure, c_k, c_scale, c_negate);

    UNPROTECT(7);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_noisy_top_k(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP k, SEXP scale, SEXP negate, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, k, scale, negate, log};
    return opendp_with_scope(measurements__make_noisy_top_k_exec, args);
}


static SEXP measurements__make_private_quantile_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP output_measure = ((SEXP *)data)[2];
    SEXP candidates = ((SEXP *)data)[3];
    SEXP alpha = ((SEXP *)data)[4];
    SEXP scale = ((SEXP *)data)[5];
    SEXP T = ((SEXP *)data)[6];
    SEXP T_candidates = ((SEXP *)data)[7];
    SEXP log = ((SEXP *)data)[8];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(output_measure);
    PROTECT(candidates);
    PROTECT(alpha);
    PROTECT(scale);
    PROTECT(T);
    PROTECT(T_candidates);
    PROTECT(log);

    char * c_T = rt_to_string(T);
    char * c_T_candidates = rt_to_string(T_candidates);
    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    AnyMeasure * c_output_measure = sexp_to_anymeasureptr(output_measure);
    AnyObject * c_candidates = sexp_to_anyobjectptr_temp(candidates, T_candidates);
    double c_alpha = Rf_asReal(alpha);
    double c_scale = Rf_asReal(scale);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_private_quantile(c_input_domain, c_input_metric, c_output_measure, c_candidates, c_alpha, c_scale);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_private_quantile(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP candidates, SEXP alpha, SEXP scale, SEXP T, SEXP T_candidates, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, candidates, alpha, scale, T, T_candidates, log};
    return opendp_with_scope(measurements__make_private_quantile_exec, args);
}


static SEXP measurements__make_randomized_response_exec(void *data) {
    SEXP categories = ((SEXP *)data)[0];
    SEXP prob = ((SEXP *)data)[1];
    SEXP T = ((SEXP *)data)[2];
    SEXP T_categories = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(categories);
    PROTECT(prob);
    PROTECT(T);
    PROTECT(T_categories);
    PROTECT(log);

    char * c_T = rt_to_string(T);
    char * c_T_categories = rt_to_string(T_categories);
    AnyObject * c_categories = sexp_to_anyobjectptr_temp(categories, T_categories);
    double c_prob = Rf_asReal(prob);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_randomized_response(c_categories, c_prob, c_T);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_randomized_response(
    SEXP categories, SEXP prob, SEXP T, SEXP T_categories, SEXP log
) {
    SEXP args[] = {categories, prob, T, T_categories, log};
    return opendp_with_scope(measurements__make_randomized_response_exec, args);
}


static SEXP measurements__make_randomized_response_bitvec_exec(void *data) {
    SEXP input_domain = ((SEXP *)data)[0];
    SEXP input_metric = ((SEXP *)data)[1];
    SEXP f = ((SEXP *)data)[2];
    SEXP constant_time = ((SEXP *)data)[3];
    SEXP log = ((SEXP *)data)[4];
    // Convert arguments to c types.
    PROTECT(input_domain);
    PROTECT(input_metric);
    PROTECT(f);
    PROTECT(constant_time);
    PROTECT(log);

    AnyDomain * c_input_domain = sexp_to_anydomainptr(input_domain);
    AnyMetric * c_input_metric = sexp_to_anymetricptr(input_metric);
    double c_f = Rf_asReal(f);
    bool c_constant_time = asLogical(constant_time);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_randomized_response_bitvec(c_input_domain, c_input_metric, c_f, c_constant_time);

    UNPROTECT(5);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_randomized_response_bitvec(
    SEXP input_domain, SEXP input_metric, SEXP f, SEXP constant_time, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, f, constant_time, log};
    return opendp_with_scope(measurements__make_randomized_response_bitvec_exec, args);
}


static SEXP measurements__make_randomized_response_bool_exec(void *data) {
    SEXP prob = ((SEXP *)data)[0];
    SEXP constant_time = ((SEXP *)data)[1];
    SEXP log = ((SEXP *)data)[2];
    // Convert arguments to c types.
    PROTECT(prob);
    PROTECT(constant_time);
    PROTECT(log);

    double c_prob = Rf_asReal(prob);
    bool c_constant_time = asLogical(constant_time);

    // Call library function.
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_randomized_response_bool(c_prob, c_constant_time);

    UNPROTECT(3);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_randomized_response_bool(
    SEXP prob, SEXP constant_time, SEXP log
) {
    SEXP args[] = {prob, constant_time, log};
    return opendp_with_scope(measurements__make_randomized_response_bool_exec, args);
}


static SEXP measurements__make_user_measurement_exec(void *data) {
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
    FfiResult_____AnyMeasurement _result = opendp_measurements__make_user_measurement(c_input_domain, c_input_metric, c_output_measure, &c_function, &c_privacy_map, c_TO);

    UNPROTECT(9);
    if(_result.tag == Err_____AnyMeasurement)
        return(extract_error(_result.err));
    AnyMeasurement* _return_value = _result.ok;
    return(anymeasurementptr_to_sexp(_return_value, log));
}

SEXP measurements__make_user_measurement(
    SEXP input_domain, SEXP input_metric, SEXP output_measure, SEXP function, SEXP privacy_map, SEXP TO, SEXP T_function, SEXP T_privacy_map, SEXP log
) {
    SEXP args[] = {input_domain, input_metric, output_measure, function, privacy_map, TO, T_function, T_privacy_map, log};
    return opendp_with_scope(measurements__make_user_measurement_exec, args);
}

